from flask import Flask
from flask_login import LoginManager
from config import Config
from .models import db, User

# Создание приложения Flask
app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')
app.config.from_object(Config)

# Инициализация базы данных
db.init_app(app)

# Инициализация Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Создаем таблицы при первом запуске
with app.app_context():
    db.create_all()
    
    # Добавляем тестовые данные, если таблицы пустые
    from .views import add_missing_services
    add_missing_services()

# Импорт маршрутов (после создания app!)
from . import views
from . import auth