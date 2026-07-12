"""Initial transactional core schema.

Revision ID: 20260712_01
Revises:
Create Date: 2026-07-12
"""

import sqlalchemy as sa
from alembic import op

revision = "20260712_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "media_assets",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("project_id", sa.String(length=32), nullable=False),
        sa.Column("original_path", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("proxy_path", sa.Text(), nullable=True),
        sa.Column("stages_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_media_assets_content_hash", "media_assets", ["content_hash"])
    op.create_index("ix_media_assets_project_id", "media_assets", ["project_id"])
    op.create_table(
        "processing_jobs",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("media_id", sa.String(length=32), nullable=False),
        sa.Column("stage", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["media_id"], ["media_assets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_processing_jobs_media_id", "processing_jobs", ["media_id"])
    op.create_index("ix_processing_jobs_media_stage", "processing_jobs", ["media_id", "stage"])
    op.create_table(
        "scenes",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("media_id", sa.String(length=32), nullable=False),
        sa.Column("start_seconds", sa.Float(), nullable=False),
        sa.Column("end_seconds", sa.Float(), nullable=False),
        sa.Column("keyframe_path", sa.Text(), nullable=False),
        sa.Column("scene_spec_json", sa.JSON(), nullable=False),
        sa.Column("stage", sa.String(length=80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["media_id"], ["media_assets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_scenes_media_id", "scenes", ["media_id"])
    op.create_index("ix_scenes_media_time", "scenes", ["media_id", "start_seconds"])
    op.create_table(
        "prompt_versions",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("scene_id", sa.String(length=32), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("payload_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["scene_id"], ["scenes.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_prompt_versions_scene_id", "prompt_versions", ["scene_id"])
    op.create_index(
        "ix_prompt_versions_scene_version",
        "prompt_versions",
        ["scene_id", "version"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_prompt_versions_scene_version", table_name="prompt_versions")
    op.drop_index("ix_prompt_versions_scene_id", table_name="prompt_versions")
    op.drop_table("prompt_versions")
    op.drop_index("ix_scenes_media_time", table_name="scenes")
    op.drop_index("ix_scenes_media_id", table_name="scenes")
    op.drop_table("scenes")
    op.drop_index("ix_processing_jobs_media_stage", table_name="processing_jobs")
    op.drop_index("ix_processing_jobs_media_id", table_name="processing_jobs")
    op.drop_table("processing_jobs")
    op.drop_index("ix_media_assets_project_id", table_name="media_assets")
    op.drop_index("ix_media_assets_content_hash", table_name="media_assets")
    op.drop_table("media_assets")
    op.drop_table("projects")
