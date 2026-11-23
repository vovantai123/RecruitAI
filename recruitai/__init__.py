import os
from datetime import timedelta
from pathlib import Path
from flask import Flask, render_template
from dotenv import load_dotenv
from .extensions import db, login, csrf, migrate


def create_app(config=None):
    load_dotenv(Path(__file__).resolve().parents[1] / '.env', override=True)
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    secret_file = Path(app.instance_path) / '.secret'
    if not secret_file.exists():
        import secrets
        secret_file.write_text(secrets.token_hex(32))
    app.config.update(SECRET_KEY=os.getenv('SECRET_KEY') or secret_file.read_text(),
        SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL') or 'sqlite:///' + str(Path(app.instance_path)/'recruitai.db').replace('\\','/'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False, MAX_CONTENT_LENGTH=10*1024*1024,
        UPLOAD_FOLDER=str(Path(app.instance_path)/'uploads'), SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax', OPENAI_API_KEY=os.getenv('OPENAI_API_KEY', ''))
    app.jinja_env.globals['timedelta'] = timedelta
    if config: app.config.update(config)
    for extension in (db, login, csrf): extension.init_app(app)
    migrate.init_app(app, db)
    from .models import User
    from .auth import bp as auth_bp
    from flask_login import login_required, current_user, logout_user
    app.register_blueprint(auth_bp)
    from .jobs import bp as jobs_bp
    app.register_blueprint(jobs_bp)
    from .candidates import bp as candidates_bp
    from .recruitment import bp as recruitment_bp
    app.register_blueprint(candidates_bp)
    app.register_blueprint(recruitment_bp)
    from .admin import bp as admin_bp
    from .cli import register_commands
    app.register_blueprint(admin_bp)
    register_commands(app)
    from werkzeug.exceptions import HTTPException
    @app.errorhandler(HTTPException)
    def http_error(e):
        headings={400:'Kiểm tra lại thông tin',403:'Bạn không có quyền truy cập',404:'Không tìm thấy nội dung',413:'Tệp quá lớn'}
        message='Tệp tải lên tối đa 10 MB.' if e.code==413 else e.description
        return render_template('error.html',code=e.code,heading=headings.get(e.code,'Yêu cầu không hợp lệ'),message=message),e.code
    @login.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id)) if user_id.isdigit() else None
    @app.before_request
    def check_active():
        if current_user.is_authenticated and not current_user.active:
            logout_user()
    @app.get('/dashboard')
    @login_required
    def dashboard():
        from datetime import datetime, timezone
        from .models import Job, Resume, Application, User, Skill, AuditEvent
        jobs = Job.query.filter_by(owner_id=current_user.id).order_by(Job.created_at.desc()).all() if current_user.role=='recruiter' else []
        stats, recent_apps, job_counts = {}, [], {}
        if current_user.role=='candidate':
            resumes = Resume.query.filter_by(owner_id=current_user.id).all()
            applications = Application.query.filter_by(candidate_id=current_user.id).order_by(Application.created_at.desc()).all()
            stats = {'resumes':len(resumes),'confirmed':sum(1 for r in resumes if r.confirmed),'applications':len(applications),'active':sum(1 for a in applications if a.status in ('submitted','reviewing','shortlisted','interview'))}
            recent_apps = applications[:3]
        elif current_user.role=='recruiter':
            applications = Application.query.join(Job).filter(Job.owner_id==current_user.id).order_by(Application.created_at.desc()).all()
            stats = {'jobs':len(jobs),'open':sum(1 for j in jobs if j.status=='open'),'applications':len(applications),'new':sum(1 for a in applications if a.status=='submitted')}
            recent_apps = applications[:4]
            for job in jobs: job_counts[job.id] = sum(1 for a in applications if a.job_id==job.id)
        else:
            stats = {'users':User.query.count(),'jobs':Job.query.count(),'skills':Skill.query.count(),'events':AuditEvent.query.count()}
        from .recruitment import STATUSES
        from .recruitment import STATUSES
        return render_template('dashboard_v2.html', jobs=jobs, stats=stats, recent_apps=recent_apps,
            job_counts=job_counts, statuses=STATUSES, today=datetime.now(timezone.utc).strftime('%d.%m.%Y'))
    @app.get('/')
    def index():
        return render_template('home.html')
    return app
