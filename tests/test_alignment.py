import pytest
from test_workflows import app, register, sign_in
from recruitai.extensions import db
from recruitai.models import User, Job, Resume, Application, Analysis


def seed(app):
    with app.app_context():
        hr=User(name='HR',email='hr@test',role='recruiter'); hr.set_password('Testing!23456')
        other=User(name='Other',email='other@test',role='recruiter'); other.set_password('Testing!23456')
        db.session.add_all([hr,other]); db.session.flush()
        job=Job(owner_id=hr.id,title='Python',company='Test',location='Remote',description='Python developer position',criteria={'skills':100,'experience':0,'education':0})
        db.session.add(job); db.session.flush()
        ids=[]
        for n in range(5):
            u=User(name=f'Candidate {n}',email=f'c{n}@test',role='candidate'); u.set_password('Testing!23456'); db.session.add(u); db.session.flush()
            r=Resume(owner_id=u.id,original_name='cv.docx',stored_name=f'{n}.docx',text='Python',profile={'skills':'Python'},confirmed=True)
            db.session.add(r); db.session.flush()
            a=Application(job_id=job.id,candidate_id=u.id,resume_id=r.id,resume_snapshot={'profile':r.profile,'text':'Python','version':1,'filename':'cv.docx','consent':True})
            db.session.add(a); db.session.flush(); ids.append(a.id)
            if n<4:
                value=[20,90,99,None][n]
                db.session.add(Analysis(application_id=a.id,jd_snapshot={'id':job.id,'version':0 if n==2 else 1},cv_snapshot={'version':1},model='combo',prompt_version='test',status='complete',result={'score':{'total':value,'lower':value or 0,'upper':value if value is not None else 100,'known_weight':0 if value is None else 100}}))
        db.session.commit()
        return ids


def test_queue_ranks_applicable_known_scores_and_separates_unknown(app):
    ids=seed(app); c=app.test_client(); sign_in(c,'hr@test')
    text=c.get('/recruitment/applications?job=1').get_data(as_text=True)
    assert text.index('Candidate 1')<text.index('Candidate 0')<text.index('Candidate 3')
    assert 'Lỗi thời' in text and 'Chưa đủ dữ liệu' in text and 'Chưa phân tích' in text
    assert 'name="job" value="1"' in text


def test_latest_applicable_analysis_and_failure_history(app):
    from recruitai.services.ranking import comparison
    ids=seed(app)
    with app.app_context():
        a=db.session.get(Application,ids[0])
        old=Analysis.query.filter_by(application_id=a.id).one()
        latest=Analysis(application_id=a.id,jd_snapshot={'version':1},cv_snapshot={'version':1},model='combo',prompt_version='test',status='complete',result={'score':{'total':None,'lower':0,'upper':100,'known_weight':0}})
        failed=Analysis(application_id=a.id,jd_snapshot={'version':1},cv_snapshot={'version':1},model='combo',prompt_version='test',status='failed')
        db.session.add_all([latest,failed]); db.session.flush()
        assert comparison(a,[failed,latest,old])['total'] is None
        latest.cv_snapshot={'version':2}
        assert comparison(a,[failed,latest,old])['total']==20
        a.job.version=2
        assert comparison(a,[failed,latest,old])['state'].startswith('Lỗi thời')


def test_clear_ui_states_and_full_width_analysis(app):
    from pathlib import Path
    from recruitai.models import Analysis
    ids=seed(app)
    with app.app_context(): Analysis.query.delete(); db.session.commit()
    c=app.test_client(); sign_in(c,'hr@test')
    text=c.get(f'/recruitment/applications/{ids[0]}').get_data(as_text=True)
    assert 'không phải điểm AI' in text
    assert f'/applications/{ids[0]}/download' in text
    assert 'aria-current="page"' in text
    assert '<section id="analysis"' in text
    c.post('/auth/logout'); sign_in(c,'c0@test')
    text=c.get('/candidates/resumes/1/review').get_data(as_text=True)
    assert 'Đã đọc văn bản' in text and 'Chưa trích xuất AI' in text


def test_recruiter_download_strict_ownership(app):
    from pathlib import Path
    ids=seed(app); Path(app.config['UPLOAD_FOLDER'],'0.docx').write_bytes(b'original CV fixture')
    c=app.test_client(); sign_in(c,'hr@test')
    response=c.get(f'/recruitment/applications/{ids[0]}/download')
    assert response.status_code==200 and response.data==b'original CV fixture'
    c.post('/auth/logout'); sign_in(c,'other@test')
    assert c.get(f'/recruitment/applications/{ids[0]}/download').status_code==403
    c.post('/auth/logout'); sign_in(c,'c0@test')
    assert c.get(f'/recruitment/applications/{ids[0]}/download').status_code==403
    c.post('/auth/logout')
    assert c.get(f'/recruitment/applications/{ids[0]}/download').status_code==302
