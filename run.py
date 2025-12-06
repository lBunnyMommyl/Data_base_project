#!/usr/bin/env python3
"""
Точка входа для запуска Flask приложения
Запускать: python run.py
"""

from app import app
import os

if __name__ == '__main__':
    # Создаем папки для шаблонов и статики если их нет
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("="*50)
    print("🚀 ЗАПУСК ВЕБ-ПРИЛОЖЕНИЯ ВЕТКЛИНИКИ")
    print("="*50)
    print("\n📊 Информация:")
    print("   Порт: 5000")
    print("   Режим: debug")
    print("\n🌐 Откройте в браузере: http://localhost:5000")
    print("="*50)
    print("\nЗапуск сервера...\n")
    
    app.run(debug=True, port=5000)