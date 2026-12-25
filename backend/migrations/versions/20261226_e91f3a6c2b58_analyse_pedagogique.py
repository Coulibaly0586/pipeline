"""analyse pédagogique : passages de pipeline check

Revision ID: e91f3a6c2b58
Revises: c4e8b1f07a93
Create Date: 2026-12-26 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e91f3a6c2b58'
down_revision: Union[str, Sequence[str], None] = 'c4e8b1f07a93'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('check_attempts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.String(length=100), nullable=False),
    sa.Column('chapter_id', sa.String(length=100), nullable=False),
    sa.Column('step_id', sa.String(length=100), nullable=False),
    sa.Column('passed', sa.Boolean(), nullable=False),
    sa.Column('failed_checks', sa.JSON(), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('check_attempts', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_check_attempts_at'), ['at'], unique=False)
        batch_op.create_index(batch_op.f('ix_check_attempts_course_id'), ['course_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_check_attempts_user_id'), ['user_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('check_attempts', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_check_attempts_user_id'))
        batch_op.drop_index(batch_op.f('ix_check_attempts_course_id'))
        batch_op.drop_index(batch_op.f('ix_check_attempts_at'))
    op.drop_table('check_attempts')
