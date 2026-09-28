from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db


def now(): return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)
    @property
    def is_active(self): return self.active
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills = db.Column(db.Text, default='')
    criteria = db.Column(db.JSON, nullable=False)
    requirements = db.Column(db.JSON, nullable=False, default=list, server_default='[]')
    status = db.Column(db.String(20), default='open', nullable=False)
    version = db.Column(db.Integer, default=1, nullable=False)
    created_at = db.Column(db.DateTime, default=now)


class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)
    profile = db.Column(db.JSON, default=dict)
    extraction = db.Column(db.JSON)
    confirmed = db.Column(db.Boolean, default=False)
    consent = db.Column(db.Boolean, default=False)
    version = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=now)


class Application(db.Model):
    __table_args__ = (db.UniqueConstraint('job_id','candidate_id'),)
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey('resume.id'), nullable=False)
    resume_snapshot = db.Column(db.JSON, nullable=False)
    status = db.Column(db.String(30), default='submitted')
    note = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=now)
    job = db.relationship('Job')
    candidate = db.relationship('User')


class Analysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    jd_snapshot = db.Column(db.JSON, nullable=False)
    cv_snapshot = db.Column(db.JSON, nullable=False)
    model = db.Column(db.String(100), nullable=False)
    prompt_version = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default='processing')
    result = db.Column(db.JSON)
    error = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=now)


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)


class AuditEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100), nullable=False)
    target = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=now)


def audit(action, target):
    from flask_login import current_user
    db.session.add(AuditEvent(actor_id=current_user.id if current_user.is_authenticated else None,
                              action=action,target=str(target)))
