from copy import deepcopy
from flask import Blueprint, request, render_template, redirect, abort, flash, current_app
from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from .auth import roles
from .extensions import db
from .models import Job, Resume, Application, Analysis, audit

bp=Blueprint('recruitment',__name__,url_prefix='/recruitment')
STATUSES={'submitted':'Đã nộp','reviewing':'Đang xem xét','shortlisted':'Vào danh sách ngắn','interview':'Mời phỏng vấn','accepted':'Được chọn','rejected':'Chưa phù hợp'}

def accessible(aid):
    application=db.get_or_404(Application,aid)
    if current_user.id not in (application.candidate_id,application.job.owner_id): abort(403)
    return application

@bp.post('/apply/<int:jid>')
@roles('candidate')
def apply(jid):
    job=db.get_or_404(Job,jid)
    resume=db.session.get(Resume,request.form.get('resume_id',type=int))
    if not resume or resume.owner_id!=current_user.id: abort(403)
    if job.status!='open' or not resume.confirmed: abort(400,description='Tin đã đóng hoặc CV chưa được xác nhận.')
    application=Application(job_id=jid,candidate_id=current_user.id,resume_id=resume.id,
        resume_snapshot={'profile':resume.profile,'text':resume.text,'version':resume.version,'consent':resume.consent,'filename':resume.original_name})
    db.session.add(application)
    try:
        db.session.flush(); audit('application.submit',application.id); db.session.commit()
    except IntegrityError:
        db.session.rollback(); abort(400,description='Bạn đã ứng tuyển vị trí này.')
    flash('Đã gửi hồ sơ đến nhà tuyển dụng.','success')
    return redirect(f'/recruitment/applications/{application.id}')

@bp.get('/applications')
@roles('candidate','recruiter')
def applications():
    query=Application.query
    if current_user.role=='candidate': query=query.filter_by(candidate_id=current_user.id)
    else: query=query.join(Job).filter(Job.owner_id==current_user.id)
    if request.args.get('job',type=int): query=query.filter(Application.job_id==request.args.get('job',type=int))
    if request.args.get('status') in STATUSES: query=query.filter(Application.status==request.args['status'])
    return render_template('applications.html',applications=query.order_by(Application.created_at.desc()).all(),statuses=STATUSES)

@bp.get('/applications/<int:aid>')
@roles('candidate','recruiter')
def detail(aid):
    application=accessible(aid)
    analyses=Analysis.query.filter_by(application_id=aid).order_by(Analysis.id.desc()).all()
    from .services.baseline import similarity
    from .services.ai import redact, redact_profile
    text=redact_profile(application.resume_snapshot['profile'],[application.candidate.name,application.candidate.email])
    jd=redact(application.job.description+'\nKỹ năng: '+(application.job.skills or ''))
    baseline=round(similarity(text,jd)*100,2)
    return render_template('analysis.html',application=application,statuses=STATUSES,analyses=analyses,baseline=baseline)

@bp.post('/applications/<int:aid>/analyze')
@roles('recruiter')
def analyze(aid):
    from .services import ai
    from .services.scoring import score
    application=accessible(aid)
    if not application.resume_snapshot.get('consent'): abort(400,description='Ứng viên chưa đồng ý gửi hồ sơ cho nhà cung cấp AI.')
    job=application.job
    profile=application.resume_snapshot['profile']
    text=ai.redact_profile(profile,[application.candidate.name,application.candidate.email])
    jd=ai.redact(job.description+'\nKỹ năng: '+(job.skills or ''))
    jd_snapshot=deepcopy({'id':job.id,'version':job.version,'title':job.title,'description':jd,'criteria':job.criteria})
    analysis=Analysis(application_id=aid,jd_snapshot=jd_snapshot,cv_snapshot={'text':text,'version':application.resume_snapshot['version']},model=ai.MODEL,prompt_version=ai.PROMPT_VERSION,status='processing')
    db.session.add(analysis); db.session.commit()
    try:
        result=ai.assess(text,jd_snapshot['description'],jd_snapshot['criteria'],current_app.config['OPENAI_API_KEY'])
        analysis.result={'assessment':result,'score':score(result,jd_snapshot['criteria'])}; analysis.status='complete'
        flash('Đã lưu đánh giá có bằng chứng. Quyết định tuyển dụng vẫn do bạn thực hiện.','success')
    except ai.AIError as e:
        analysis.status='failed'; analysis.error=str(e); flash(str(e),'error')
    audit('analysis.'+analysis.status,analysis.id); db.session.commit()
    return redirect(f'/recruitment/applications/{aid}')

@bp.post('/applications/<int:aid>/status')
@roles('recruiter')
def status(aid):
    application=accessible(aid)
    status=request.form.get('status',''); note=request.form.get('note','').strip()
    if status not in STATUSES or len(note)>2000: abort(400,description='Trạng thái không hợp lệ hoặc ghi chú vượt 2.000 ký tự.')
    application.status=status; application.note=note
    audit('application.status.'+status,aid); db.session.commit()
    flash('Đã cập nhật quyết định của nhà tuyển dụng.','success')
    return redirect(f'/recruitment/applications/{aid}')
