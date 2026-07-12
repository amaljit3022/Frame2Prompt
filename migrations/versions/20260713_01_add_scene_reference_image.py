"""Add optional local reference image to scenes.

Revision ID: 20260713_01
Revises: 20260712_01
Create Date: 2026-07-13
"""

import sqlalchemy as sa
from alembic import op

revision = "20260713_01"
down_revision = "20260712_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("scenes", sa.Column("reference_image_path", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("scenes", "reference_image_path")
