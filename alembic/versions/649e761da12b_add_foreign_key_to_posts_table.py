"""add foreign-key to posts table

Revision ID: 649e761da12b
Revises: 2c4ea1d391db
Create Date: 2025-10-27 21:37:48.794683

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "649e761da12b"
down_revision: Union[str, Sequence[str], None] = "2c4ea1d391db"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("posts", sa.Column("owner_id", sa.Integer(), nullable=False))
    op.create_foreign_key(
        "post_users_fk",
        source_table="posts",
        referent_table="users",
        local_cols=["owner_id"],
        remote_cols=["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("posts", "owner_id")
    op.drop_constraint("post_users_f", table_name="posts")

    pass
