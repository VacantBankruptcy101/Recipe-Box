"""add recipe created_at

Revision ID: fb81e6645bd6
Revises: 7bb22fdecd83
Create Date: 2026-12-13 17:52:51.768623

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'fb81e6645bd6'
down_revision = '7bb22fdecd83'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.add_column(sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False))



def downgrade():
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.drop_column('created_at')

