#!/usr/bin/env python3
"""
Скрипт для создания таблиц в базе данных.
Запускать: python init_db.py
"""

import os
from werkzeug.security import generate_password_hash

# Создаем приложение Flask вручную
from flask import Flask
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    return app

def init_database():
    """Создает все таблицы в базе данных"""
    print("Инициализация базы данных...")
    
    app = create_app()
    
    # Импортируем модели после создания app
    from app.models import db, User
    
    # Инициализируем БД
    db.init_app(app)
    
    # Удаляем старую БД если существует
    db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"Старая база данных удалена: {db_path}")
    
    # Создаем все таблицы
    with app.app_context():
        db.create_all()
        print("\n✅ Таблицы успешно созданы:")
        print("1. users - Пользователи системы")
        print("2. doctors - Врачи")
        print("3. clients - Клиенты")
        print("4. pets - Питомцы")
        print("5. services - Услуги")
        print("6. visits - Визиты")
        print("7. visit_services - Услуги в визитах")
        print("8. doctor_service - Связь врачей и услуг")
        
        # Создаем тестового администратора для входа
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin_user = User(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                email='admin@vetpost.ru',
                full_name='Администратор Системы',
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print("\n✅ Создан тестовый администратор:")
            print("   Логин: admin")
            print("   Пароль: admin123")
        
        # Выводим информацию о БД
        print(f"\n📁 Файл базы данных: {db_path}")
        print("💾 Готово! Теперь запустите generate_data.py для заполнения данными")
    
    print("\n" + "="*50)
    print("✅ ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ ЗАВЕРШЕНА!")
    print("="*50)

if __name__ == '__main__':
    init_database()