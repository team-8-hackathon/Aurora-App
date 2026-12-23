"""Commands to run when a new version is released. Both are safe to repeat."""
import os

import click
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from flask import current_app
from flask.cli import AppGroup
from flask_migrate import upgrade

from .models import Admin, Blog, SplashParagraph, Testimonial, Topic, db
from .seeds import starter_content

release_commands = AppGroup("release", help="Prepare the database for this version.")


def schema_state():
    """Compare the database with this version: "current", "behind" or "ahead".

    A revision this version has never heard of comes from a newer one. That is
    normal while an upgrade is rolling out, and after a rollback.
    """
    config = current_app.extensions["migrate"].migrate.get_config()
    scripts = ScriptDirectory.from_config(config)
    with db.engine.connect() as conn:
        revision = MigrationContext.configure(conn).get_current_revision()
    if revision == scripts.get_current_head():
        return "current"
    known = {script.revision for script in scripts.walk_revisions()}
    return "behind" if revision is None or revision in known else "ahead"


@release_commands.command("migrate")
def migrate():
    """Upgrade the database, unless it is already newer than this version."""
    if schema_state() == "ahead":
        click.echo("Database is newer than this version. Nothing to migrate.")
        return
    upgrade()
    click.echo("Database is up to date.")


@release_commands.command("seed")
def seed():
    """Create the first admin and starter content in a new database."""
    # Only a new database has no admin. Content an admin deleted must stay deleted.
    new = Admin.query.first() is None
    if new:
        db.session.add(
            Admin(username=setting("ADMIN_USERNAME"), password=setting("ADMIN_PASSWORD"))
        )
        click.echo("Created the first admin.")
    if new and not any(m.query.first() for m in (Topic, Blog, Testimonial, SplashParagraph)):
        db.session.add_all(starter_content())
        click.echo("Added starter content.")
    db.session.commit()
    click.echo("Seeding finished.")


def setting(name):
    value = os.environ.get(name)
    if not value:
        raise click.ClickException(f"{name} is not set")
    return value
