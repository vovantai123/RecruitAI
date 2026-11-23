import pytest


def test_public_board():
    from recruitai import create_app
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://'})
    assert 'Việc làm'.encode() in app.test_client().get('/').data


@pytest.fixture
def app(tmp_path):
    from recruitai import create_app
    from recruitai.extensions import db
    app = create_app({'TESTING': True, 'WTF_CSRF_ENABLED': False,
                      'SQLALCHEMY_DATABASE_URI': 'sqlite://',
                      'UPLOAD_FOLDER': str(tmp_path), 'OPENAI_API_KEY': ''})
    with app.app_context():
        db.create_all()
    yield app


def register(client, email='candidate@example.test', role='candidate'):
    return client.post('/auth/register', data={'name':'Người thử nghiệm','email':email,
                       'password':'Testing!23456','role':role}, follow_redirects=True)


def sign_in(client, email):
    return client.post('/auth/login', data={'email':email,'password':'Testing!23456'}, follow_redirects=True)


def test_accounts(app):
    from recruitai.models import User
    c = app.test_client()
    assert register(c).status_code == 200
    with app.app_context():
        user = User.query.one()
        assert user.password_hash != 'Testing!23456'
        assert user.check_password('Testing!23456')
    assert 'Không gian làm việc'.encode() in sign_in(c, 'candidate@example.test').data
    assert c.post('/auth/logout').status_code == 302
    assert c.get('/dashboard').status_code == 302
    assert register(c, 'admin@example.test', 'admin').status_code == 400
    assert register(c).status_code == 400


def test_job_lifecycle(app):
    from recruitai.models import Job
    c = app.test_client()
    register(c, 'hr@example.test', 'recruiter'); sign_in(c, 'hr@example.test')
    data = {'title':'Python Developer','company':'Công ty thử nghiệm','location':'Hà Nội',
            'description':'Xây dựng API Python Flask và kiểm thử ứng dụng.',
            'skills': 'Python, Flask', 'skills_weight':'50', 'experience_weight':'30', 'education_weight':'20'}
    assert c.post('/jobs/new', data=data).status_code == 302
    with app.app_context():
        job = Job.query.one(); jid = job.id
        assert job.criteria['skills'] == 50
    assert b'Python Developer' in c.get('/jobs?q=Python').data
    c.post('/auth/logout'); register(c, 'other@example.test','recruiter'); sign_in(c,'other@example.test')
    assert c.post(f'/jobs/{jid}/edit',data=data).status_code == 403
    c.post('/auth/logout'); sign_in(c,'hr@example.test')
    data['description'] += ' SQL.'
    assert c.post(f'/jobs/{jid}/edit',data=data).status_code == 302
    assert c.post(f'/jobs/{jid}/close').status_code == 302
    with app.app_context():
        assert db_job(app, jid).status == 'closed'
        assert db_job(app, jid).version == 3


def test_resume_application_workflow(app):
    from test_documents import make_docx
    from recruitai.models import Resume, Application, Job
    from recruitai.extensions import db
    c=app.test_client()
    register(c,'hr@example.test','recruiter'); sign_in(c,'hr@example.test')
    c.post('/jobs/new',data={'title':'Python Engineer','company':'Synthetic company','location':'Remote','description':'Python Flask backend engineer with SQL experience.','skills':'Python','skills_weight':50,'experience_weight':30,'education_weight':20})
    with app.app_context(): jid=Job.query.one().id
    c.post('/auth/logout'); register(c); sign_in(c,'candidate@example.test')
    assert c.post('/candidates/resumes',data={'file':(make_docx(),'cv.docx')}).status_code==302
    with app.app_context(): rid=Resume.query.one().id
    assert c.post(f'/recruitment/apply/{jid}',data={'resume_id':rid}).status_code==400
    profile={'skills':'Python','experience':'Flask API. 3 years building services.', 'education':'', 'projects':'', 'certifications':''}
    assert c.post(f'/candidates/resumes/{rid}/review',data=profile).status_code==302
    assert c.get(f'/candidates/resumes/{rid}/download').status_code==200
    assert c.post(f'/recruitment/apply/{jid}',data={'resume_id':rid}).status_code==302
    assert c.post(f'/recruitment/apply/{jid}',data={'resume_id':rid}).status_code==302
    with app.app_context():
        applications=Application.query.order_by(Application.id).all()
        assert len(applications)==2
        application=applications[0]; aid=application.id
        assert application.resume_snapshot['profile']['skills']=='Python'
    profile['skills']='Python, SQL'
    c.post(f'/candidates/resumes/{rid}/review',data=profile)
    with app.app_context(): assert Application.query.order_by(Application.id).first().resume_snapshot['profile']['skills']=='Python'
    assert c.post(f'/candidates/resumes/{rid}/delete').status_code==400
    c.post('/auth/logout'); register(c,'intruder@example.test'); sign_in(c,'intruder@example.test')
    assert c.get(f'/candidates/resumes/{rid}/download').status_code==403
    assert c.get(f'/recruitment/applications/{aid}').status_code==403
    c.post('/auth/logout'); sign_in(c,'hr@example.test')
    assert c.get(f'/recruitment/applications/{aid}').status_code==200
    assert c.post(f'/recruitment/applications/{aid}/status',data={'status':'interview','note':'Mời phỏng vấn kỹ thuật'}).status_code==302
    with app.app_context(): assert db.session.get(Application, aid).status=='interview'
    assert c.post(f'/recruitment/applications/{aid}/status',data={'status':'made-up'}).status_code==400


def test_analysis_consent_failure_and_history(app, monkeypatch):
    from recruitai.models import Resume, Application, Analysis, User, Job
    from recruitai.extensions import db
    from recruitai.services import ai
    c=app.test_client()
    register(c,'hr@example.test','recruiter'); register(c)
    with app.app_context():
        hr=User.query.filter_by(role='recruiter').one(); user=User.query.filter_by(role='candidate').one()
        job=Job(owner_id=hr.id,title='Python',company='Synthetic',location='Remote',description='Python API role',criteria={'skills':50,'experience':30,'education':20})
        resume=Resume(owner_id=user.id,original_name='cv.docx',stored_name='fake.docx',text='Python Flask',profile={'skills':'Python Flask'},confirmed=True)
        db.session.add_all([job,resume]); db.session.flush()
        a=Application(job_id=job.id,candidate_id=user.id,resume_id=resume.id,resume_snapshot={'profile':{'skills':'Python Flask'},'consent':False,'version':1,'text':'Python Flask','filename':'cv.docx'})
        db.session.add(a); db.session.commit(); aid=a.id; rid=resume.id
    sign_in(c,'candidate@example.test')
    assert c.post(f'/candidates/resumes/{rid}/extract').status_code==400
    result=c.post(f'/candidates/resumes/{rid}/extract',data={'consent':'yes'},follow_redirects=True)
    assert b'OPENAI_API_KEY' in result.data
    c.post('/auth/logout'); sign_in(c,'hr@example.test')
    assert c.post(f'/recruitment/applications/{aid}/analyze').status_code==400
    with app.app_context():
        a=db.session.get(Application,aid); a.resume_snapshot={**a.resume_snapshot,'consent':True}; db.session.commit()
    result=c.post(f'/recruitment/applications/{aid}/analyze',follow_redirects=True)
    assert b'OPENAI_API_KEY' in result.data
    with app.app_context():
        analysis=Analysis.query.one(); assert analysis.status=='failed' and analysis.result is None
    data={'criteria':{key:{'score':None,'evidence':[],'reason':'Chưa đủ dữ liệu'} for key in ('skills','experience','education')},'strengths':[],'gaps':[],'unknowns':['Kinh nghiệm chưa rõ']}
    data['criteria']['skills']={'score':80,'evidence':['Python'],'reason':'Có Python'}
    monkeypatch.setattr(ai,'assess',lambda *args: data)
    assert c.post(f'/recruitment/applications/{aid}/analyze',follow_redirects=True).status_code==200
    with app.app_context():
        successful=Analysis.query.filter_by(status='complete').one()
        assert successful.result['score']['lower']==40
        assert successful.model=='combo' and successful.jd_snapshot['version']==1
        db.session.get(Job,successful.jd_snapshot['id']).version+=1; db.session.commit()
    assert 'cần đánh giá lại'.encode() in c.get(f'/recruitment/applications/{aid}').data


def test_admin_controls(app):
    from recruitai.models import User, Skill, AuditEvent
    from recruitai.extensions import db
    runner=app.test_cli_runner()
    result=runner.invoke(args=['create-admin','--email','admin@example.test','--name','Admin'],input='AdminPassword123\nAdminPassword123\n')
    assert result.exit_code==0, result.output
    c=app.test_client(); register(c)
    c.post('/auth/login',data={'email':'admin@example.test','password':'AdminPassword123'})
    assert c.get('/admin').status_code==200
    assert c.post('/admin/skills',data={'name':'Python'}).status_code==302
    with app.app_context():
        assert Skill.query.one().name=='Python'
        uid=User.query.filter_by(role='candidate').one().id
    assert c.post(f'/admin/users/{uid}/toggle').status_code==302
    with app.app_context():
        assert not db.session.get(User,uid).active
        assert AuditEvent.query.count()>0
    c.post('/auth/logout')
    assert sign_in(c,'candidate@example.test').status_code==400


def test_security_boundaries(app):
    from io import BytesIO
    from recruitai.models import User, Job
    from recruitai.extensions import db
    from test_documents import make_docx
    c=app.test_client()
    assert c.post('/auth/logout').status_code==302
    register(c); sign_in(c,'candidate@example.test')
    assert c.get('/admin').status_code==403
    assert c.get('/jobs/new').status_code==403
    assert c.post('/candidates/resumes',data={'file':(BytesIO(b'bad'),'evil.pdf')}).status_code==400
    assert c.post('/candidates/resumes',data={'file':(BytesIO(b'x'*(10*1024*1024+1)),'huge.pdf')}).status_code==413
    assert c.post('/candidates/resumes',data={'file':(make_docx(),'wrong.exe')}).status_code==400
    with app.app_context():
        user=User.query.one(); user.active=False; db.session.commit()
    assert c.get('/candidates/resumes').status_code==302
    app.config['WTF_CSRF_ENABLED']=True
    assert c.post('/auth/login',data={'email':'x','password':'x'}).status_code==400


def test_baseline_in_application_view(app):
    from recruitai.models import User, Job, Resume, Application
    from recruitai.extensions import db
    c=app.test_client(); register(c); sign_in(c,'candidate@example.test')
    with app.app_context():
        user=User.query.one()
        job=Job(owner_id=user.id,title='Python',company='Synthetic',location='Remote',description='Python Flask',criteria={'skills':50,'experience':30,'education':20},status='closed')
        resume=Resume(owner_id=user.id,original_name='cv.docx',stored_name='cv.docx',text='Python Flask',confirmed=True,profile={'skills':'Python Flask'})
        db.session.add_all([job,resume]); db.session.flush()
        a=Application(job_id=job.id,candidate_id=user.id,resume_id=resume.id,resume_snapshot={'profile':resume.profile,'text':resume.text,'version':1,'filename':'cv.docx','consent':False})
        db.session.add(a); db.session.commit(); aid=a.id; jid=job.id; rid=resume.id
    assert c.post(f'/recruitment/apply/{jid}',data={'resume_id':rid}).status_code==400
    assert b'TF-IDF' in c.get(f'/recruitment/applications/{aid}').data


def db_job(app, jid):
    from recruitai.models import Job
    from recruitai.extensions import db
    return db.session.get(Job, jid)
