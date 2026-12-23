from concurrent.futures import ThreadPoolExecutor, TimeoutError

from flask import Blueprint, current_app
from sqlalchemy.exc import SQLAlchemyError

from .release import schema_state

health_routes = Blueprint("health", __name__)
HEALTH_PATHS = ("/healthz", "/readyz")

# A hung database never raises an error, so the check runs on its own thread and
# we stop waiting for it. One thread means repeated checks cannot pile up.
READY_SECONDS = 4
checker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="readyz")


def check_schema(app):
    with app.app_context():
        return schema_state()


@health_routes.route("/healthz")
def healthz():
    """The process is up. Never checks the database, so an outage there does not
    cause healthy copies of the app to be restarted."""
    return {"status": "ok"}


@health_routes.route("/readyz")
def readyz():
    """This copy can serve visitors."""
    check = checker.submit(check_schema, current_app._get_current_object())
    try:
        state = check.result(timeout=READY_SECONDS)
    except (SQLAlchemyError, TimeoutError) as error:
        check.cancel()
        current_app.logger.warning("Not ready, database error: %r", error)
        return {"status": "not ready", "reason": "database"}, 503
    if state == "behind":
        return {"status": "not ready", "reason": "schema"}, 503
    return {"status": "ready"}
