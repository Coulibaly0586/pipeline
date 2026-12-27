"""résumés en français de la veille

Revision ID: c7e2a9f4d815
Revises: b5d1c8e2f704
Create Date: 2026-12-27 20:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c7e2a9f4d815'
down_revision: Union[str, Sequence[str], None] = 'b5d1c8e2f704'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('news_items', schema=None) as batch_op:
        batch_op.add_column(sa.Column('resume_fr', sa.Text(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('news_items', schema=None) as batch_op:
        batch_op.drop_column('resume_fr')
