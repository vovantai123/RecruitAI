import re
import click
from .extensions import db
from .models import User, AuditEvent


def register_commands(app):
    @app.cli.command('create-admin')
    @click.option('--email',prompt=True)
    @click.option('--name',prompt=True)
    @click.password_option()
    def create_admin(email,name,password):
        email=email.strip().lower()
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or not name.strip() or not 10<=len(password)<=128:
            raise click.ClickException('Email, họ tên hoặc mật khẩu không hợp lệ (10–128 ký tự).')
        if User.query.filter_by(email=email).first(): raise click.ClickException('Email đã tồn tại.')
        user=User(email=email,name=name.strip(),role='admin'); user.set_password(password)
        db.session.add(user); db.session.flush()
        db.session.add(AuditEvent(actor_id=user.id,action='admin.create',target=str(user.id)))
        db.session.commit(); click.echo('Đã tạo tài khoản quản trị.')
