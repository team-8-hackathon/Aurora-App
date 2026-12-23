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
        "connect_args": {"connect_timeout": 3},
    }
    # Turn on only behind a proxy that serves HTTPS
    FORCE_HTTPS = enabled("FORCE_HTTPS")
