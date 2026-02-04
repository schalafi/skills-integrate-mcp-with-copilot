"""initial migration

Revision ID: 0001_initial
Revises: 
Create Date: 2026-02-04 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'activities',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=200), nullable=False, unique=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('schedule', sa.String(length=200), nullable=True),
        sa.Column('max_participants', sa.Integer(), nullable=True),
        sa.Column('participants_json', sa.Text(), nullable=True),
    )


def downgrade():
    op.drop_table('activities')
