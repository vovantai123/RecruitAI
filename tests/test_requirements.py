import json
from test_workflows import app, register, sign_in
import pytest
from recruitai.services.ai import AIError


def test_job_requirement_form_persists_contract(app):
    from recruitai.models import Job
    c=app.test_client(); register(c,'hr@example.test','recruiter'); sign_in(c,'hr@example.test')
    items=[{'id':'r1','text':'Python','kind':'mandatory','weight':100,'applicable':True}]
    data={'title':'Python','company':'Test','location':'Remote','description':'Python developer position','skills_weight':100,'experience_weight':0,'education_weight':0,'requirements_json':json.dumps(items)}
    assert c.post('/jobs/new',data=data).status_code==302
    with app.app_context(): assert Job.query.one().requirements==items
    assert b'requirements_json' in c.get('/jobs/1/edit').data
    data['requirements_json']='{}'
    assert c.post('/jobs/1/edit',data=data).status_code==400


def test_requirement_analysis_route(app, monkeypatch):
    from test_alignment import seed
    from recruitai.models import Job, Analysis
    from recruitai.extensions import db
    from recruitai.services import ai
    ids=seed(app)
    with app.app_context():
        Analysis.query.delete()
        Job.query.one().requirements=[{'id':'r1','text':'Python','kind':'mandatory','weight':100,'applicable':True}]; db.session.commit()
    def completion(system,payload,key):
        assert payload['requirements'][0]['text']=='Python'
        return {'requirements':[{'id':'r1','state':'met','evidence':['Python'],'jd_evidence':'Python','reason':'Explicit'}]}
    monkeypatch.setattr(ai,'completion',completion)
    c=app.test_client(); sign_in(c,'hr@test')
    response=c.post(f'/recruitment/applications/{ids[0]}/analyze',follow_redirects=True)
    assert response.status_code==200
    with app.app_context():
        a=Analysis.query.order_by(Analysis.id.desc()).first()
        assert a.result['score']['total']==100
        assert a.jd_snapshot['requirements'][0]['kind']=='mandatory'
    assert 'Có bằng chứng đáp ứng' in response.get_data(as_text=True)


def test_individual_prompt_disambiguates_jd_quote_source(monkeypatch):
    from recruitai.services import ai
    def completion(system, payload, key):
        assert 'jd_evidence MUST equal the text field of that exact requirements item' in system
        assert 'Do not quote the separate jd field for jd_evidence' in system
        return {'requirements':[{'id':'r1','state':'met','evidence':['Python'],'jd_evidence':'Python','reason':'Explicit'}]}
    monkeypatch.setattr(ai,'completion',completion)
    ai.assess_individual('Python','Python required.',[{'id':'r1','text':'Python','kind':'mandatory','weight':100,'applicable':True}],'')


def test_requirement_contract_and_applicability():
    from recruitai.services.requirements import validate_requirements, assess_requirements, aggregate
    requirements=[{'id':'r1','text':'Python','kind':'mandatory','weight':70,'applicable':True}, {'id':'r2','text':'SQL','kind':'preferred','weight':30,'applicable':False}]
    validate_requirements(requirements)
    result={'requirements':[{'id':'r1','state':'unknown','evidence':[],'reason':'Not stated','jd_evidence':'Python'}, {'id':'r2','state':'met','evidence':['SQL'],'reason':'Explicit SQL','jd_evidence':'SQL'}]}
    assess_requirements(result,'SQL',requirements)
    assert aggregate(result,requirements)=={'lower':0,'upper':100,'total':None,'known_weight':0}
    result['requirements'][0].update(state='not_met',evidence=['SQL'])
    assert aggregate(result,requirements)['total']==0
    result['requirements'][0]['evidence']=['invented']
    with pytest.raises(AIError): assess_requirements(result,'SQL',requirements)
    result['requirements'][0].update(evidence=[],state='not_met')
    with pytest.raises(AIError): assess_requirements(result,'SQL',requirements)
    requirements[1]['id']='r1'
    with pytest.raises(ValueError): validate_requirements(requirements)
