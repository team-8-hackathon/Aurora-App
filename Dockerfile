# The React build is the same on every platform, so build it natively once.
FROM --platform=$BUILDPLATFORM node:22-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /srv/aurora
ENV FLASK_APP=app PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
COPY migrations/ migrations/
COPY --from=frontend /frontend/build/ app/static/

# A number, so Kubernetes can confirm it is not root
USER 10001
EXPOSE 5001
CMD ["gunicorn", "--bind=0.0.0.0:5001", "--workers=2", "--worker-class=gthread", "--threads=16", "--worker-tmp-dir=/dev/shm", "--access-logfile=-", "--graceful-timeout=30", "app:app"]
