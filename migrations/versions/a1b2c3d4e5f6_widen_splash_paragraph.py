"""Widen splashparagraphs.paragraph to fit the founder bio

Revision ID: a1b2c3d4e5f6
Revises: 762826f5a6cb
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1b2c3d4e5f6'
down_revision = '762826f5a6cb'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('splashparagraphs', 'paragraph', type_=sa.String(length=1000))


def downgrade():
    op.alter_column('splashparagraphs', 'paragraph', type_=sa.String(length=250))
