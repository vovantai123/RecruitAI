from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

db = SQLAlchemy()
login = LoginManager()
login.login_view = 'auth.login_view'
login.login_message = 'Vui lòng đăng nhập để tiếp tục.'
login.login_message_category = 'info'
csrf = CSRFProtect()
migrate = Migrate()
