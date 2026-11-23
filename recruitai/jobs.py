from flask import Blueprint, request, render_template, redirect, abort, flash
from flask_login import current_user
from .auth import roles
from .extensions import db
from .models import Job, audit

bp = Blueprint('jobs', __name__, url_prefix='/jobs')

@bp.get('')
def listing():
    query = Job.query.filter_by(status='open')
    q = request.args.get('q','').strip()[:150]
    location = request.args.get('location','').strip()[:150]
    if q: query = query.filter(db.or_(Job.title.ilike('%'+q+'%'),Job.skills.ilike('%'+q+'%'),Job.company.ilike('%'+q+'%')))
    if location: query = query.filter(Job.location.ilike('%'+location+'%'))
    return render_template('jobs_v2.html', jobs=query.order_by(Job.created_at.desc()).all(), q=q, location=location)

@bp.get('/<int:jid>')
def detail(jid):
    job = db.get_or_404(Job,jid)
    resumes = []
    if current_user.is_authenticated and current_user.role=='candidate':
        from .models import Resume
        resumes = Resume.query.filter_by(owner_id=current_user.id,confirmed=True).all()
    return render_template('job_detail.html', job=job, resumes=resumes)

def owned(jid):
    job = db.get_or_404(Job,jid)
    if job.owner_id != current_user.id: abort(403)
    return job

@bp.route('/new', methods=['GET','POST'])
@bp.route('/<int:jid>/edit', methods=['GET','POST'])
@roles('recruiter')
def edit(jid=None):
    job = owned(jid) if jid else None
    if request.method=='POST':
        data = {key: request.form.get(key,'').strip() for key in ('title','company','location','description','skills')}
        try:
            import json
            from .services.requirements import validate_requirements
            requirements=validate_requirements(json.loads(request.form.get('requirements_json','[]') or '[]'))
            criteria = {key:int(request.form.get(key+'_weight','0')) for key in ('skills','experience','education')}
            if sum(criteria.values())!=100 or any(v<0 or v>100 for v in criteria.values()): raise ValueError()
            if any(not data[k] or len(data[k])>150 for k in ('title','company','location')) or not 20<=len(data['description'])<=20000 or len(data['skills'])>2000: raise ValueError()
        except ValueError:
            return render_template('job_form.html', job=job, error='Điền đủ thông tin. JD từ 20 đến 20.000 ký tự; trọng số không âm và tổng bằng 100.'),400
        if not job:
            job = Job(owner_id=current_user.id,**data,criteria=criteria)
            db.session.add(job)
        else:
            for key,value in data.items(): setattr(job,key,value)
            job.criteria=criteria; job.version+=1
        job.requirements=requirements
        db.session.flush(); audit('job.save',job.id); db.session.commit()
        flash('Đã lưu vị trí tuyển dụng.','success')
        return redirect(f'/jobs/{job.id}')
    return render_template('job_form.html',job=job)

@bp.post('/<int:jid>/close')
@roles('recruiter')
def close(jid):
    job=owned(jid)
    if job.status!='closed': job.status='closed'; job.version+=1
    audit('job.close',jid); db.session.commit()
    flash('Tin đã đóng, không nhận thêm đơn mới.','success')
    return redirect(f'/jobs/{jid}')
