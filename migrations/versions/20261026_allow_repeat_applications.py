"""Allow candidates to submit the same resume to a job more than once."""
from alembic import op

revision = '20261026_allow_repeat_applications'
down_revision = '20260928_requirements'
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    bind.exec_driver_sql('PRAGMA foreign_keys=OFF')
    bind.exec_driver_sql('''CREATE TABLE application_new (
        id INTEGER NOT NULL PRIMARY KEY,
        job_id INTEGER NOT NULL,
        candidate_id INTEGER NOT NULL,
        resume_id INTEGER NOT NULL,
        resume_snapshot JSON NOT NULL,
        status VARCHAR(30), note TEXT, created_at DATETIME,
        FOREIGN KEY(candidate_id) REFERENCES user (id),
        FOREIGN KEY(job_id) REFERENCES job (id),
        FOREIGN KEY(resume_id) REFERENCES resume (id)
    )''')
    bind.exec_driver_sql('''INSERT INTO application_new
        (id, job_id, candidate_id, resume_id, resume_snapshot, status, note, created_at)
        SELECT id, job_id, candidate_id, resume_id, resume_snapshot, status, note, created_at
        FROM application''')
    bind.exec_driver_sql('DROP TABLE application')
    bind.exec_driver_sql('ALTER TABLE application_new RENAME TO application')
    bind.exec_driver_sql('PRAGMA foreign_keys=ON')


def downgrade():
    with op.batch_alter_table('application') as batch:
        batch.create_unique_constraint('unique_job_candidate', ['job_id', 'candidate_id'])
