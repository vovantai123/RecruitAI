from copy import deepcopy
from flask import Blueprint, request, render_template, redirect, abort, flash, current_app
from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from .auth import roles
from .extensions import db
from .models import Job, Resume, Application, Analysis, audit

bp=Blueprint('recruitment',__name__,url_prefix='/recruitment')
STATUSES={'submitted':'Đã nộp','reviewing':'Đang xem xét','shortlisted':'Vào danh sách ngắn','interview':'Mời phỏng vấn','accepted':'Được chọn','rejected':'Chưa phù hợp'}

def _auto_analyze(application):
    from .services import ai
    from .services.scoring import score
    if not application.resume_snapshot.get('consent'): return
    job=application.job; text=ai.redact_profile(application.resume_snapshot['profile'],[application.candidate.name,application.candidate.email]); jd=ai.redact(job.description+'\nKỹ năng: '+(job.skills or ''))
    snapshot={'id':job.id,'version':job.version,'title':job.title,'description':jd,'criteria':job.criteria,'requirements':[{**r,'text':ai.redact(r['text'])} for r in (job.requirements or [])]}
    analysis=Analysis(application_id=application.id,jd_snapshot=snapshot,cv_snapshot={'text':text,'version':application.resume_snapshot['version']},model=ai.MODEL,prompt_version='requirements-v2' if job.requirements else ai.PROMPT_VERSION,status='processing'); db.session.add(analysis); db.session.commit()
    try:
        if snapshot['requirements']:
            from .services.requirements import aggregate
            result=ai.assess_individual(text,snapshot['description'],snapshot['requirements'],current_app.config['OPENAI_API_KEY']); total=aggregate(result,snapshot['requirements'])
        else:
            result=ai.assess(text,snapshot['description'],snapshot['criteria'],current_app.config['OPENAI_API_KEY']); total=score(result,snapshot['criteria'])
        analysis.result={'assessment':result,'score':total}; analysis.status='complete'
    except ai.AIError as e: analysis.status='failed'; analysis.error=str(e)
    audit('analysis.'+analysis.status,analysis.id); db.session.commit()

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
    db.session.flush(); audit('application.submit',application.id); db.session.commit()
    flash('Đã gửi hồ sơ đến nhà tuyển dụng. Hệ thống đang tự phân tích một lần.','success')
    _auto_analyze(application)
    return redirect(f'/recruitment/applications/{application.id}')

@bp.get('/applications')
@roles('candidate','recruiter')
def applications():
    query=Application.query
    if current_user.role=='candidate': query=query.filter_by(candidate_id=current_user.id)
    else: query=query.join(Job).filter(Job.owner_id==current_user.id)
    if request.args.get('job',type=int): query=query.filter(Application.job_id==request.args.get('job',type=int))
    if request.args.get('status') in STATUSES: query=query.filter(Application.status==request.args['status'])
    applications=query.order_by(Application.created_at.desc()).all()
    q=request.args.get('q','').strip()[:150]
    if q and current_user.role=='recruiter':
        needle=q.casefold()
        def matches(a):
            hay=[a.candidate.name,a.candidate.email,*filter(None,(a.resume_snapshot.get('profile') or {}).values())]
            return needle in ' '.join(hay).casefold()
        applications=[a for a in applications if matches(a)]
    from .services.ranking import comparison
    comparisons={a.id:comparison(a,Analysis.query.filter_by(application_id=a.id).order_by(Analysis.id.desc()).all()) for a in applications}
    if current_user.role=='recruiter':
        applications.sort(key=lambda a:(a.job_id, comparisons[a.id]['total'] is None, -(comparisons[a.id]['total'] or 0), a.id))
    return render_template('applications.html',applications=applications,statuses=STATUSES,comparisons=comparisons)

@bp.get('/applications/<int:aid>')
@roles('candidate','recruiter')
def detail(aid):
    application=accessible(aid)
    analyses=Analysis.query.filter(Analysis.application_id==aid, Analysis.status!='failed').order_by(Analysis.id.desc()).all()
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
    if Analysis.query.filter(Analysis.application_id==aid, Analysis.status.in_(('complete','processing'))).first():
        flash('Hồ sơ đã được phân tích tự động khi ứng viên nộp đơn.','success')
        return redirect(f'/recruitment/applications/{aid}')
    if not application.resume_snapshot.get('consent'): abort(400,description='Ứng viên chưa đồng ý gửi hồ sơ cho nhà cung cấp AI.')
    job=application.job
    profile=application.resume_snapshot['profile']
    text=ai.redact_profile(profile,[application.candidate.name,application.candidate.email])
    jd=ai.redact(job.description+'\nKỹ năng: '+(job.skills or ''))
    jd_snapshot=deepcopy({'id':job.id,'version':job.version,'title':job.title,'description':jd,'criteria':job.criteria,'requirements':[{**r,'text':ai.redact(r['text'])} for r in (job.requirements or [])]})
    analysis=Analysis(application_id=aid,jd_snapshot=jd_snapshot,cv_snapshot={'text':text,'version':application.resume_snapshot['version']},model=ai.MODEL,prompt_version='requirements-v2' if job.requirements else ai.PROMPT_VERSION,status='processing')
    db.session.add(analysis); db.session.commit()
    try:
        if jd_snapshot['requirements']:
            from .services.requirements import aggregate
            result=ai.assess_individual(text,jd_snapshot['description'],jd_snapshot['requirements'],current_app.config['OPENAI_API_KEY'])
            total=aggregate(result,jd_snapshot['requirements'])
        else:
            result=ai.assess(text,jd_snapshot['description'],jd_snapshot['criteria'],current_app.config['OPENAI_API_KEY'])
            total=score(result,jd_snapshot['criteria'])
        analysis.result={'assessment':result,'score':total}; analysis.status='complete'
        flash('Đã lưu đánh giá có bằng chứng. Quyết định tuyển dụng vẫn do bạn thực hiện.','success')
    except ai.AIError as e:
        analysis.status='failed'; analysis.error=str(e); flash(str(e),'error')
    audit('analysis.'+analysis.status,analysis.id); db.session.commit()
    return redirect(f'/recruitment/applications/{aid}')

@bp.get('/applications/<int:aid>/download')
@roles('recruiter')
def download(aid):
    from flask import send_from_directory
    application=db.get_or_404(Application,aid)
    if application.job.owner_id != current_user.id: abort(403)
    resume=db.get_or_404(Resume,application.resume_id)
    if resume.owner_id != application.candidate_id: abort(403)
    response=send_from_directory(current_app.config['UPLOAD_FOLDER'],resume.stored_name,as_attachment=True,download_name=resume.original_name)
    audit('application.download',aid); db.session.commit()
    return response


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
