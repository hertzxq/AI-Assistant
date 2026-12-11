"""add support tickets table

Revision ID: 60dcdd548e05
Revises: d558cbdc1129
Create Date: 2026-12-02 22:19:06.438165

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "60dcdd548e05"
down_revision: Union[str, Sequence[str], None] = "d558cbdc1129"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "support_tickets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("thread_id", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("support_tickets")
