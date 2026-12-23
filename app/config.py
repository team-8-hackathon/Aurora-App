import os


def required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is not set")
    return value


def enabled(name):
    return os.environ.get(name, "").lower() == "true"


class Config:
    SECRET_KEY = required("SECRET_KEY")
    # SQLAlchemy only accepts the postgresql:// spelling
    SQLALCHEMY_DATABASE_URI = required("DATABASE_URL").replace(
        "postgres://", "postgresql://", 1
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = enabled("SQL_ECHO")
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        # Each worker has 16 threads (see Dockerfile). At most 5 can be stuck on a
        # hung database. Others give up after a second, leaving room for /healthz.
        "pool_size": 5,
        "max_overflow": 0,
        "pool_timeout": 1,
        "connect_args": {
            "connect_timeout": 3,
            # Notice a dead server in about 10 seconds
            "keepalives_idle": 5,
            "keepalives_interval": 2,
            "keepalives_count": 3,
        },
    }
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    # Turn on only behind a proxy that serves HTTPS
    FORCE_HTTPS = enabled("FORCE_HTTPS")
