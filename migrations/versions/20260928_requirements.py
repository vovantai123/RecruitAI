"""Add requirement contract without rewriting legacy snapshots."""
from alembic import op
import sqlalchemy as sa
revision = '20260928_requirements'
down_revision = '09349116b567'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('job', sa.Column('requirements', sa.JSON(), nullable=False, server_default='[]'))


def downgrade():
    with op.batch_alter_table('job') as batch:
        batch.drop_column('requirements')
