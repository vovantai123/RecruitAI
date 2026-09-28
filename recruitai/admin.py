from flask import Blueprint, request, render_template, redirect, abort, flash
from flask_login import current_user
from .auth import roles
from .extensions import db
from .models import User, Job, Skill, AuditEvent, audit

bp=Blueprint('admin',__name__,url_prefix='/admin')

@bp.get('')
@roles('admin')
def index():
    return render_template('admin.html',users=User.query.order_by(User.id).all(),jobs=Job.query.order_by(Job.id.desc()).all(),skills=Skill.query.order_by(Skill.name).all(),events=AuditEvent.query.order_by(AuditEvent.id.desc()).limit(100).all())

@bp.post('/users/<int:uid>/toggle')
@roles('admin')
def toggle_user(uid):
    user=db.get_or_404(User,uid)
    if user.role=='admin': abort(400,description='Không khóa tài khoản quản trị qua giao diện.')
    user.active=not user.active
    audit('user.activate' if user.active else 'user.deactivate',uid); db.session.commit()
    flash('Đã cập nhật trạng thái tài khoản.','success'); return redirect('/admin')

@bp.post('/jobs/<int:jid>/toggle')
@roles('admin')
def toggle_job(jid):
    job=db.get_or_404(Job,jid); job.status='closed' if job.status=='open' else 'open'; job.version+=1
    audit('admin.job.'+job.status,jid); db.session.commit()
    flash('Đã cập nhật trạng thái tin.','success'); return redirect('/admin')

@bp.post('/skills')
@roles('admin')
def add_skill():
    name=request.form.get('name','').strip()
    if not name or len(name)>100 or Skill.query.filter(db.func.lower(Skill.name)==name.lower()).first(): abort(400,description='Tên kỹ năng trống, quá dài hoặc đã tồn tại.')
    skill=Skill(name=name); db.session.add(skill); db.session.flush(); audit('skill.add',skill.id); db.session.commit()
    return redirect('/admin')

@bp.post('/skills/<int:sid>/delete')
@roles('admin')
def delete_skill(sid):
    skill=db.get_or_404(Skill,sid); audit('skill.delete',sid); db.session.delete(skill); db.session.commit()
    return redirect('/admin')
