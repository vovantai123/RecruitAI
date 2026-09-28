import re
from functools import wraps
from flask import Blueprint, request, render_template, redirect, url_for, abort, flash
from flask_login import login_user, logout_user, login_required, current_user
from .extensions import db
from .models import User

bp = Blueprint('auth', __name__, url_prefix='/auth')

def roles(*allowed):
    def decorate(fn):
        @wraps(fn)
        @login_required
        def wrapped(*args, **kwargs):
            if not current_user.active or current_user.role not in allowed: abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorate

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', '')
        if not name or len(name)>100 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or len(email)>254 or not 10<=len(password)<=128 or role not in ('candidate', 'recruiter'):
            return render_template('auth.html', register=True, error='Kiểm tra họ tên, email, vai trò và mật khẩu (10–128 ký tự).'), 400
        if User.query.filter_by(email=email).first():
            return render_template('auth.html', register=True, error='Email đã được đăng ký.'), 400
        user = User(name=name,email=email,role=role)
        user.set_password(password)
        db.session.add(user); db.session.commit()
        flash('Tài khoản đã được tạo. Vui lòng đăng nhập.', 'success')
        return redirect(url_for('auth.login_view'))
    return render_template('auth.html', register=True)

@bp.route('/login', methods=['GET', 'POST'])
def login_view():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email','').strip().lower()).first()
        if not user or not user.check_password(request.form.get('password','')) or not user.active:
            return render_template('auth.html', error='Email hoặc mật khẩu không hợp lệ, hoặc tài khoản đã bị khóa.'), 400
        login_user(user)
        return redirect(url_for('dashboard'))
    return render_template('auth.html')

@bp.post('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))
