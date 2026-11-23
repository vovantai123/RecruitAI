from copy import deepcopy

import pytest


@pytest.mark.parametrize('indent', ['', '  \t'])
@pytest.mark.parametrize('path', ['assessment', 'baseline', 'extraction'])
def test_profile_redaction_at_consumption_boundary(app, monkeypatch, indent, path):
    from recruitai.services import ai, baseline
    from recruitai.models import Analysis
    profile = {'skills': 'Python',
               'experience': indent + 'Địa chỉ: 123 Đường ABC, Hà Nội\nAPI engineer 2019 - 2024',
               'education': 'Degree 2010 - 2014'}
    client, aid, _, rid = seed_application(app, profile)
    payloads = []
    def completion(system, payload, key):
        payloads.append(deepcopy(payload))
        if path == 'extraction':
            return {field: [] for field in ai.FIELDS}
        return assessment()
    monkeypatch.setattr(ai, 'completion', completion)
    if path == 'baseline':
        def similarity(cv, jd):
            payloads.append({'cv': cv})
            return 0.0
        monkeypatch.setattr(baseline, 'similarity', similarity)
        assert client.get(f'/recruitment/applications/{aid}').status_code == 200
    elif path == 'extraction':
        client.post('/auth/logout')
        sign_in(client, 'candidate@example.test')
        assert client.post(f'/candidates/resumes/{rid}/extract', data={'consent': 'yes'}).status_code == 302
    else:
        assert client.post(f'/recruitment/applications/{aid}/analyze').status_code == 302
        with app.app_context():
            assert Analysis.query.one().cv_snapshot['text'] == payloads[0]['cv']
    text = payloads[0]['cv']
    assert '123 Đường ABC' not in text
    assert 'Hà Nội' not in text
    assert 'API engineer 2019 - 2024' in text
    assert 'Degree 2010 - 2014' in text
    assert 'Python' in text

from test_workflows import app, register, sign_in


WEIGHTS = {'skills': 50, 'experience': 30, 'education': 20}


def seed_application(app, profile=None):
    from recruitai.extensions import db
    from recruitai.models import Application, Job, Resume, User
    client = app.test_client()
    register(client, 'hr@example.test', 'recruiter')
    register(client)
    profile = profile or {'skills': 'Python', 'experience': 'API', 'education': 'Degree'}
    with app.app_context():
        hr = User.query.filter_by(role='recruiter').one()
        candidate = User.query.filter_by(role='candidate').one()
        job = Job(owner_id=hr.id, title='Python', company='Synthetic', location='Remote',
                  description='Python API role', criteria=deepcopy(WEIGHTS))
        resume = Resume(owner_id=candidate.id, original_name='cv.docx', stored_name='fake.docx',
                        text='\n'.join(profile.values()), profile=profile, confirmed=True)
        db.session.add_all([job, resume])
        db.session.flush()
        application = Application(job_id=job.id, candidate_id=candidate.id, resume_id=resume.id,
                                  resume_snapshot={'profile': profile, 'consent': True, 'version': 1})
        db.session.add(application)
        db.session.commit()
        aid, jid, rid = application.id, job.id, resume.id
    sign_in(client, 'hr@example.test')
    return client, aid, jid, rid


def assessment():
    return {'criteria': {key: {'score': value, 'evidence': [evidence], 'reason': 'Synthetic evidence'}
                         for key, value, evidence in [('skills', 80, 'Python'), ('experience', 20, 'API'), ('education', 60, 'Degree')]},
            'strengths': [], 'gaps': [], 'unknowns': []}


def test_recruiter_candidate_search(app):
    from recruitai.extensions import db
    from recruitai.models import Application, Resume, User
    client, _, jid, _ = seed_application(app)
    with app.app_context():
        first = User.query.filter_by(email='candidate@example.test').one()
        first.name = 'Lê Văn An'
        other = User(name='Trần Thị Bình', email='binh@example.test', password_hash='x', role='candidate')
        db.session.add(other)
        db.session.flush()
        profile = {'skills': 'Java Spring', 'experience': 'Backend', 'education': 'Cử nhân'}
        resume = Resume(owner_id=other.id, original_name='cv-binh.pdf', stored_name='fake-binh.pdf',
                        text='\n'.join(profile.values()), profile=profile, confirmed=True)
        db.session.add(resume)
        db.session.flush()
        db.session.add(Application(job_id=jid, candidate_id=other.id, resume_id=resume.id,
                                   resume_snapshot={'profile': profile, 'consent': True, 'version': 1}))
        db.session.commit()
    queue = client.get('/recruitment/applications').data
    assert 'Lê Văn An'.encode() in queue and 'Trần Thị Bình'.encode() in queue
    by_name = client.get('/recruitment/applications', query_string={'q': 'Trần Thị'}).data
    assert 'Trần Thị Bình'.encode() in by_name
    assert 'Lê Văn An'.encode() not in by_name
    by_skill = client.get('/recruitment/applications', query_string={'q': 'Java Spring'}).data
    assert 'Trần Thị Bình'.encode() in by_skill
    assert 'Lê Văn An'.encode() not in by_skill
    by_other_skill = client.get('/recruitment/applications', query_string={'q': 'Python'}).data
    assert 'Lê Văn An'.encode() in by_other_skill
    assert 'Trần Thị Bình'.encode() not in by_other_skill


def test_analysis_uses_snapshot_when_job_changes_after_commit(app, monkeypatch):
    from sqlalchemy import event, update
    from sqlalchemy.orm import Session
    from recruitai.extensions import db
    from recruitai.models import Analysis, Job
    from recruitai.services import ai
    client, aid, jid, _ = seed_application(app)
    payloads = []
    def completion(system, payload, key):
        payloads.append(deepcopy(payload))
        return assessment()
    monkeypatch.setattr(ai, 'completion', completion)
    changed = []
    def edit_job(session):
        if changed:
            return
        changed.append(True)
        # Simulate a concurrent committed JD edit at the processing commit boundary.
        with db.engine.begin() as connection:
            connection.execute(update(Job).where(Job.id == jid).values(
                criteria={'skills': 0, 'experience': 100, 'education': 0},
                description='Changed JD', version=2))
        # Also mutate the loaded JSON object: the snapshot must not share it.
        for item in session.identity_map.values():
            if isinstance(item, Job):
                item.criteria.update(skills=0, experience=100, education=0)
    event.listen(Session, 'after_commit', edit_job)
    try:
        assert client.post(f'/recruitment/applications/{aid}/analyze').status_code == 302
    finally:
        event.remove(Session, 'after_commit', edit_job)
    with app.app_context():
        analysis = Analysis.query.one()
        assert analysis.jd_snapshot['criteria'] == WEIGHTS
        assert payloads[0]['weights'] == analysis.jd_snapshot['criteria']
        assert payloads[0]['jd'] == analysis.jd_snapshot['description']
        assert analysis.jd_snapshot['version'] == 1
        assert db.session.get(Job, jid).criteria == {'skills': 0, 'experience': 100, 'education': 0}
        assert analysis.result['score'] == {'lower': 58, 'upper': 58, 'total': 58, 'known_weight': 100}
