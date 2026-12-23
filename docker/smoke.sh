#!/usr/bin/env bash
# Checks a built image the way a deployment uses it.
#   docker/smoke.sh <image>          run the checks, then clean up
#   KEEP=1 docker/smoke.sh <image>   leave Aurora running on port 5001
set -euo pipefail

image=${1:?usage: docker/smoke.sh <image>}
port=${PORT:-5001}
url=http://localhost:$port
net=aurora-smoke
settings=(
  -e SECRET_KEY=smoke-only
  -e DATABASE_URL=postgresql://aurora:aurora@aurora-smoke-db/aurora
  -e ADMIN_USERNAME=owner
  -e ADMIN_PASSWORD=smoke-pass
)

cleanup() {
  docker rm -f aurora-smoke-app aurora-smoke-db >/dev/null 2>&1 || true
  docker network rm $net >/dev/null 2>&1 || true
}
finish() {
  code=$?
  if [ $code -ne 0 ]; then docker logs aurora-smoke-app 2>&1 | tail -30 || true; fi
  if [ $code -ne 0 ] || [ -z "${KEEP:-}" ]; then cleanup; fi
  rm -f "$cookies"
}
cookies=$(mktemp)
trap finish EXIT

ok() { echo "ok    $1"; }
fail() { echo "FAIL  $1"; exit 1; }
status() { curl -s -o /dev/null -w '%{http_code}' "$url$1" || true; }
wait_for() { # path, status
  for _ in $(seq 60); do [ "$(status "$1")" = "$2" ] && return 0; sleep 0.5; done
  fail "$1 never returned $2, last was $(status "$1")"
}

cleanup
if startup=$(docker run --rm "$image" 2>&1); then fail "starts without SECRET_KEY"; fi
grep -q 'SECRET_KEY is not set' <<<"$startup" || fail "startup error does not name SECRET_KEY"
ok "refuses to start without settings"

docker network create $net >/dev/null
docker run -d --name aurora-smoke-db --network $net -e POSTGRES_USER=aurora \
  -e POSTGRES_PASSWORD=aurora -e POSTGRES_DB=aurora postgres:17-alpine >/dev/null
for _ in $(seq 60); do
  docker exec aurora-smoke-db psql -h 127.0.0.1 -U aurora -c 'select 1' >/dev/null 2>&1 && break
  sleep 0.5
done
docker run -d --name aurora-smoke-app --network $net -p "$port:5001" "${settings[@]}" "$image" >/dev/null

wait_for /healthz 200
[ "$(status /readyz)" = 503 ] || fail "ready before migrating"
ok "not ready before migrating"

docker run --rm --network $net "${settings[@]}" "$image" flask release migrate >/dev/null
docker run --rm --network $net "${settings[@]}" "$image" flask release seed >/dev/null
wait_for /readyz 200
ok "ready after migrate and seed"

curl -sf "$url/" | grep -q '<title>Aurora</title>' || fail "home page"
ok "home page loads"

[ "$(curl -sf "$url/api/splash/" | grep -o '"header"' | wc -l | tr -d ' ')" = 8 ] || fail "home page text"
ok "home page has its text"

curl -s -c "$cookies" -o /dev/null "$url/api/auth/"
curl -sf -b "$cookies" -d 'username=owner&password=smoke-pass' "$url/api/auth/login" | grep -q '"username":"owner"' || fail "admin login"
ok "admin can log in"

[ "$(docker exec aurora-smoke-app id -u)" = 10001 ] || fail "runs as the wrong user"
ok "runs as user 10001"

docker pause aurora-smoke-db >/dev/null
for _ in $(seq 20); do curl -s -m 8 -o /dev/null "$url/api/topics/" & done
sleep 1
slowest=$(for _ in $(seq 10); do curl -s -m 5 -o /dev/null -w '%{http_code} %{time_total}\n' "$url/healthz" || true; done | sort -k2 -n | tail -1)
frozen=$(curl -s -m 6 -o /dev/null -w '%{http_code}' "$url/readyz" || true)
docker unpause aurora-smoke-db >/dev/null
wait
awk -v s="$slowest" 'BEGIN { split(s, a, " "); exit !(a[1] == 200 && a[2] < 2) }' || fail "health check with a frozen database: $slowest"
[ "$frozen" = 503 ] || fail "ready with a frozen database: $frozen"
wait_for /readyz 200
ok "stays healthy while the database is frozen, then recovers (slowest check: ${slowest#* }s)"

start=$SECONDS
docker stop -t 20 aurora-smoke-app >/dev/null
[ $((SECONDS - start)) -lt 10 ] || fail "slow to stop"
ok "stops cleanly"

if [ -n "${KEEP:-}" ]; then
  docker start aurora-smoke-app >/dev/null
  wait_for /readyz 200
  echo "Aurora is running at $url (admin: owner / smoke-pass)"
fi
