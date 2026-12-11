"""add hnsw index to embedding

Revision ID: d558cbdc1129
Revises: c75763b59dc3
Create Date: 2026-12-01 20:44:22.765021

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "d558cbdc1129"
down_revision: Union[str, Sequence[str], None] = "c75763b59dc3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(
        "ix_chunks_embedding",
        "chunks",
        ["embedding"],
        unique=False,
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "ix_chunks_embedding",
        table_name="chunks",
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )
