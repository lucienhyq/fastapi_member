"""add point_settings table

Revision ID: 248fe0ec120b
Revises: 094d6c1392e2
Create Date: 2026-11-30 15:27:08.251298

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '248fe0ec120b'
down_revision: Union[str, Sequence[str], None] = '094d6c1392e2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    if not sa.inspect(bind).has_table('point_settings'):
        op.create_table(
            'point_settings',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('is_enabled', sa.Boolean(), nullable=False, comment='积分功能总开关'),
            sa.Column('register_bonus', sa.Integer(), nullable=False, comment='新会员注册成功赠送积分'),
            sa.Column('referral_bonus', sa.Integer(), nullable=False, comment='推荐人奖励积分'),
            sa.Column('invitee_bonus', sa.Integer(), nullable=False, comment='受邀新人额外奖励积分'),
            sa.Column('updated_by', sa.Integer(), nullable=True, comment='最后修改人管理员ID'),
            sa.Column('updated_at', sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index(op.f('ix_point_settings_id'), 'point_settings', ['id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_point_settings_id'), table_name='point_settings')
    op.drop_table('point_settings')
