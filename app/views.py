from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from . import app
from .models import db, Doctor, Service, User, Client, Pet, Visit, VisitService
from datetime import datetime
import json

# Главная страница
@app.route('/')
def index():
    doctors_count = Doctor.query.count()
    pets_count = Pet.query.count()
    services_count = Service.query.count()
    
    # Проверяем количество услуг, если меньше 25 - добавляем
    if services_count < 25:
        add_missing_services()
        services_count = Service.query.count()
    
    # Получаем 10 услуг для главной
    services = Service.query.limit(10).all()
    
    return render_template('index.html',
                         doctors_count=doctors_count,
                         pets_count=pets_count,
                         services_count=services_count,
                         services=services)

def add_missing_services():
    """Добавляет недостающие услуги до 25"""
    existing_services = Service.query.all()
    existing_names = [s.name for s in existing_services]
    
    additional_services = [
        # Консультации
        ("Экстренная консультация", "Срочный осмотр при острых состояниях", 1500, 30, "consultation"),
        ("Онлайн-консультация", "Дистанционная консультация по видеосвязи", 1000, 30, "consultation"),
        ("Консультация по питанию", "Подбор рациона и диеты", 1200, 40, "consultation"),
        ("Консультация по поведению", "Коррекция нежелательного поведения", 1800, 60, "consultation"),
        ("Выездная консультация", "Осмотр животного на дому", 2500, 60, "consultation"),
        
        # Вакцинация
        ("Вакцинация от лейкоза", "Для кошек от вирусного лейкоза", 1700, 15, "vaccination"),
        ("Вакцинация от лептоспироза", "Для собак от лептоспироза", 1600, 15, "vaccination"),
        ("Вакцинация хорька", "Комплексная вакцинация для хорьков", 2000, 20, "vaccination"),
        ("Вакцинация кролика", "От миксоматоза и ВГБК", 1800, 15, "vaccination"),
        ("Экспресс-вакцинация", "Срочная вакцинация без записи", 2000, 10, "vaccination"),
        
        # Анализы
        ("Гормональные исследования", "Анализ на гормоны щитовидной железы", 2500, 15, "analysis"),
        ("Аллергопробы", "Тестирование на аллергены", 3000, 30, "analysis"),
        ("Цитология новообразований", "Исследование опухолей", 2000, 15, "analysis"),
        ("Анализ на инфекции", "ПЦР-диагностика инфекций", 2200, 15, "analysis"),
        ("Биохимия крови расширенная", "Подробный биохимический анализ", 1800, 10, "analysis"),
        
        # Процедуры
        ("Физиотерапия", "Лечебные процедуры для восстановления", 1500, 40, "procedure"),
        ("Ингаляционная терапия", "Лечение дыхательных путей", 1200, 30, "procedure"),
        ("Капельницы", "Внутривенные инфузии", 800, 30, "procedure"),
        ("Перевязки", "Смена повязок и обработка ран", 500, 20, "procedure"),
        ("Зондирование", "Диагностические и лечебные процедуры", 2000, 45, "procedure"),
        
        # Операции
        ("Удаление инородного тела", "Из ЖКТ или дыхательных путей", 5000, 90, "surgery"),
        ("Онкологические операции", "Удаление злокачественных опухолей", 10000, 180, "surgery"),
        ("Офтальмологические операции", "Операции на глазах", 8000, 120, "surgery"),
        ("Ортопедические операции", "Лечение переломов и вывихов", 7000, 150, "surgery"),
        ("Эндоскопические операции", "Малоинвазивные вмешательства", 9000, 120, "surgery"),
    ]
    
    added = 0
    for name, description, price, duration, category in additional_services:
        if name not in existing_names:
            service = Service(
                name=name,
                description=description,
                price=price,
                duration_minutes=duration,
                category=category
            )
            db.session.add(service)
            added += 1
    
    if added > 0:
        db.session.commit()
        print(f"✅ Добавлено {added} новых услуг")
    
    return added

# Страница врачей
@app.route('/doctors')
def doctors():
    doctors_list = Doctor.query.all()
    return render_template('doctors.html', doctors=doctors_list)

# Страница услуг
@app.route('/services')
def services():
    services_list = Service.query.all()
    return render_template('services.html', services=services_list)

# Страница записи на прием
@app.route('/book', methods=['GET', 'POST'])
def book_visit():
    if request.method == 'POST':
        # Проверяем, авторизован ли пользователь
        if not current_user.is_authenticated:
            return jsonify({
                'success': False,
                'message': 'Пожалуйста, войдите в систему или зарегистрируйтесь',
                'requires_login': True
            })
        
        # Получаем данные из формы
        data = request.get_json()
        
        doctor_id = data.get('doctor_id')
        scheduled_datetime = data.get('scheduled_datetime')
        service_ids = data.get('service_ids', [])
        pet_id = data.get('pet_id')
        notes = data.get('notes', '')
        
        # Проверяем обязательные поля
        if not doctor_id or not scheduled_datetime or not pet_id:
            return jsonify({
                'success': False,
                'message': 'Пожалуйста, заполните все обязательные поля'
            })
        
        # Парсим дату и время
        try:
            scheduled_datetime = datetime.fromisoformat(scheduled_datetime.replace('Z', '+00:00'))
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Неверный формат даты и времени'
            })
        
        # Проверяем, что питомец принадлежит текущему пользователю
        pet = Pet.query.get(pet_id)
        if not pet or pet.owner_id != current_user.id:
            return jsonify({
                'success': False,
                'message': 'Выбранный питомец не найден или не принадлежит вам'
            })
        
        # Создаем визит
        visit = Visit(
            pet_id=pet_id,
            doctor_id=doctor_id,
            scheduled_datetime=scheduled_datetime,
            notes=notes,
            status='scheduled'
        )
        
        db.session.add(visit)
        db.session.flush()  # Получаем ID визита
        
        # Добавляем услуги к визиту
        total_price = 0
        for service_id in service_ids:
            service = Service.query.get(service_id)
            if service:
                visit_service = VisitService(
                    visit_id=visit.id,
                    service_id=service_id,
                    quantity=1,
                    price_at_visit=service.price
                )
                db.session.add(visit_service)
                total_price += service.price
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'✅ Запись успешно создана! Общая стоимость: {total_price} ₽',
            'visit_id': visit.id,
            'total_price': total_price
        })
    
    # GET запрос - показываем форму
    doctors = Doctor.query.all()
    services = Service.query.all()
    
    # Если пользователь авторизован, получаем его питомцев
    pets = []
    if current_user.is_authenticated:
        pets = Pet.query.filter_by(owner_id=current_user.id).all()
    
    return render_template('book.html', 
                         doctors=doctors, 
                         services=services,
                         pets=pets)

# Получение питомцев пользователя (API)
@app.route('/api/my_pets')
@login_required
def get_my_pets():
    pets = Pet.query.filter_by(owner_id=current_user.id).all()
    
    pets_data = []
    for pet in pets:
        pets_data.append({
            'id': pet.id,
            'name': pet.name,
            'species': pet.species,
            'breed': pet.breed,
            'birth_year': pet.birth_year
        })
    
    return jsonify({'success': True, 'pets': pets_data})

# Страница визитов
@app.route('/visits')
def visits():
    visits_list = Visit.query.order_by(Visit.scheduled_datetime.desc()).limit(20).all()
    return render_template('visits.html', visits=visits_list)