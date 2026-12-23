from flask import Blueprint, current_app
from sqlalchemy.exc import SQLAlchemyError

from .release import schema_state

health_routes = Blueprint("health", __name__)
HEALTH_PATHS = ("/healthz", "/readyz")


@health_routes.route("/healthz")
def healthz():
    """The process is up. Never checks the database, so an outage there does not
    cause healthy copies of the app to be restarted."""
    return {"status": "ok"}


@health_routes.route("/readyz")
def readyz():
    """This copy can serve visitors."""
    try:
        state = schema_state()
    except SQLAlchemyError as error:
        current_app.logger.warning("Not ready, database error: %s", error)
        return {"status": "not ready", "reason": "database"}, 503
    if state == "behind":
        return {"status": "not ready", "reason": "schema"}, 503
    return {"status": "ready"}
