"""indices révélés (site et CLI)

Revision ID: f3b7d2a91c64
Revises: e91f3a6c2b58
Create Date: 2026-12-27 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3b7d2a91c64'
down_revision: Union[str, Sequence[str], None] = 'e91f3a6c2b58'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('hint_reveals',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.String(length=100), nullable=False),
    sa.Column('chapter_id', sa.String(length=100), nullable=False),
    sa.Column('step_id', sa.String(length=100), nullable=False),
    sa.Column('level', sa.Integer(), nullable=False),
    sa.Column('source', sa.String(length=10), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'course_id', 'chapter_id', 'step_id', 'level')
    )
    with op.batch_alter_table('hint_reveals', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_hint_reveals_at'), ['at'], unique=False)
        batch_op.create_index(batch_op.f('ix_hint_reveals_course_id'), ['course_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_hint_reveals_user_id'), ['user_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('hint_reveals', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_hint_reveals_user_id'))
        batch_op.drop_index(batch_op.f('ix_hint_reveals_course_id'))
        batch_op.drop_index(batch_op.f('ix_hint_reveals_at'))
    op.drop_table('hint_reveals')
