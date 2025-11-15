"""add published on the post table

Revision ID: 76b6ab38ef0c
Revises: 649e761da12b
Create Date: 2025-11-03 09:04:49.732762

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "76b6ab38ef0c"
down_revision: Union[str, Sequence[str], None] = "649e761da12b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "posts",
        sa.Column("published", sa.Boolean, nullable=False, server_default="TRUE"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("posts", "published")
