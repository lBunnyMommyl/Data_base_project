#!/usr/bin/env python3
"""
Генерация тестовых данных для ветклиники.
Требуется: 25 услуг, 2 админа, 5 врачей, 10 клиентов, 15 питомцев, записи на прием.
Запускать: python generate_data.py
"""

# Создаем приложение Flask вручную для работы с контекстом
from flask import Flask
from config import Config
from werkzeug.security import generate_password_hash
from faker import Faker
import random
from datetime import datetime, timedelta
import os

# Создаем приложение
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    return app

# Инициализируем приложение
app = create_app()

# Теперь импортируем модели после создания app
from app.models import db, User, Doctor, Client, Pet, Service, Visit, VisitService

# Инициализируем БД с приложением
db.init_app(app)

fake = Faker('ru_RU')  # Русские данные

def generate_services():
    """Генерация 25 услуг ветклиники"""
    print("Генерация услуг...")
    
    services_data = [
        # Консультации
        ("Первичный осмотр терапевта", "Осмотр животного, сбор анамнеза", 800, 30, "consultation"),
        ("Повторный осмотр терапевта", "Повторный прием после лечения", 500, 20, "consultation"),
        ("Консультация хирурга", "Осмотр перед операцией", 1000, 30, "consultation"),
        ("Консультация дерматолога", "Осмотр кожи и шерсти", 900, 30, "consultation"),
        ("Консультация кардиолога", "Обследование сердца", 1200, 40, "consultation"),
        ("Консультация офтальмолога", "Осмотр глаз", 1100, 30, "consultation"),
        ("Консультация невролога", "Неврологический осмотр", 1300, 40, "consultation"),
        ("Консультация стоматолога", "Осмотр зубов и полости рта", 900, 25, "consultation"),
        
        # Вакцинация
        ("Вакцинация от бешенства", "Ежегодная обязательная вакцина", 1500, 15, "vaccination"),
        ("Комплексная вакцинация", "От основных инфекционных заболеваний", 2000, 20, "vaccination"),
        ("Вакцинация котенка", "Первичный комплекс для котят", 1800, 25, "vaccination"),
        ("Вакцинация щенка", "Первичный комплекс для щенков", 2200, 25, "vaccination"),
        ("Вакцина от лишая", "Дерматофития", 1700, 15, "vaccination"),
        ("Вакцина от пироплазмоза", "Для собак", 1600, 15, "vaccination"),
        
        # Анализы
        ("Общий анализ крови", "Базовый анализ крови", 800, 10, "analysis"),
        ("Биохимический анализ крови", "Расширенный анализ", 1500, 10, "analysis"),
        ("Анализ мочи", "Общий анализ мочи", 600, 10, "analysis"),
        ("Анализ кала", "На паразитов", 500, 10, "analysis"),
        ("Цитологическое исследование", "Исследование клеток", 2000, 15, "analysis"),
        ("Гормональный профиль", "Анализ гормонов", 2500, 15, "analysis"),
        
        # Процедуры
        ("Стрижка когтей", "Безболезненная стрижка", 300, 10, "procedure"),
        ("Чистка ушей", "Профессиональная чистка", 400, 15, "procedure"),
        ("Чистка зубов", "Ультразвуковая чистка", 2500, 40, "procedure"),
        ("Вычесывание колтунов", "Удаление свалявшейся шерсти", 700, 30, "procedure"),
        ("Обработка от паразитов", "Капли на холку", 800, 10, "procedure"),
        ("Стрижка животного", "Гигиеническая стрижка", 1500, 45, "procedure"),
        ("Уход за глазами", "Промывание, обработка", 400, 15, "procedure"),
        
        # Операции
        ("Кастрация кота", "Плановая операция", 3000, 60, "surgery"),
        ("Стерилизация кошки", "Плановая операция", 5000, 90, "surgery"),
        ("Кастрация кобеля", "Плановая операция", 4000, 70, "surgery"),
        ("Стерилизация суки", "Плановая операция", 6000, 120, "surgery"),
        ("Удаление опухоли", "Хирургическое вмешательство", 8000, 180, "surgery"),
        ("Наложение швов", "Наложение хирургических швов", 2000, 40, "surgery"),
        ("Вправление вывиха", "Вправление сустава", 3500, 60, "surgery"),
    ]
    
    services = []
    for name, description, price, duration, category in services_data:
        service = Service(
            name=name,
            description=description,
            price=price,
            duration_minutes=duration,
            category=category
        )
        services.append(service)
        db.session.add(service)
    
    db.session.commit()
    print(f"✅ Создано {len(services)} услуг")
    return services

def generate_users():
    """Генерация пользователей: 2 админа, 5 врачей, 10 клиентов"""
    print("\nГенерация пользователей...")
    
    users = []
    
    # 1. Администраторы (2)
    admins_data = [
        ("admin1", "Администратор Иванов", "admin1@vetclinic.ru"),
        ("admin2", "Администратор Петрова", "admin2@vetclinic.ru"),
    ]
    
    for username, full_name, email in admins_data:
        user = User(
            username=username,
            password_hash=generate_password_hash("admin123"),
            email=email,
            full_name=full_name,
            role='admin'
        )
        users.append(user)
        db.session.add(user)
    
    # 2. Врачи (5)
    specializations = ["Терапевт", "Хирург", "Дерматолог", "Кардиолог", "Офтальмолог"]
    doctor_names = [
        ("doc1", "Иванов Сергей Петрович"),
        ("doc2", "Петрова Анна Владимировна"),
        ("doc3", "Сидорова Мария Ивановна"),
        ("doc4", "Козлов Алексей Дмитриевич"),
        ("doc5", "Николаев Дмитрий Сергеевич"),
    ]
    
    doctors = []
    for i, (username, full_name) in enumerate(doctor_names):
        user = User(
            username=username,
            password_hash=generate_password_hash("doctor123"),
            email=f"{username}@vetclinic.ru",
            full_name=full_name,
            role='doctor'
        )
        users.append(user)
        db.session.add(user)
        db.session.flush()  # Получаем ID пользователя
        
        # Создаем врача
        doctor = Doctor(
            id=user.id,
            specialization=specializations[i % len(specializations)],
            room_number=f"10{i+1}",
            work_schedule="Пн-Пт: 09:00-18:00, Сб: 10:00-16:00"
        )
        doctors.append(doctor)
        db.session.add(doctor)
    
    # 3. Клиенты (10)
    clients = []
    for i in range(10):
        username = f"client{i+1}"
        user = User(
            username=username,
            password_hash=generate_password_hash("client123"),
            email=fake.email(),
            full_name=fake.name(),
            role='client'
        )
        users.append(user)
        db.session.add(user)
        db.session.flush()
        
        # Создаем клиента
        client = Client(
            id=user.id,
            phone=fake.phone_number(),
            address=fake.address()
        )
        clients.append(client)
        db.session.add(client)
    
    db.session.commit()
    print(f"✅ Создано {len(users)} пользователей:")
    print(f"  - Администраторов: 2")
    print(f"  - Врачей: 5")
    print(f"  - Клиентов: 10")
    
    return users, doctors, clients

def generate_pets(clients):
    """Генерация 15 питомцев для клиентов"""
    print("\nГенерация питомцев...")
    
    species_list = ["Кошка", "Собака", "Кролик", "Хомяк", "Попугай", "Морская свинка", "Шиншилла"]
    cat_breeds = ["Британская", "Сиамская", "Мейн-кун", "Сфинкс", "Персидская", "Бенгальская", "Рэгдолл"]
    dog_breeds = ["Лабрадор", "Овчарка", "Такса", "Пудель", "Чихуахуа", "Йоркширский терьер", "Бульдог"]
    
    pet_names_male = ["Барсик", "Мурзик", "Васька", "Рыжик", "Кузя", "Тиша", "Сёма", "Гарфилд", "Персик", "Том"]
    pet_names_female = ["Мурка", "Соня", "Луна", "Зося", "Ася", "Багира", "Клеопатра", "Снежка", "Маруся", "Лилу"]
    
    pets = []
    for i in range(15):
        owner = random.choice(clients)
        
        species = random.choice(species_list)
        if species == "Кошка":
            breed = random.choice(cat_breeds)
            name = random.choice(pet_names_female if random.choice([True, False]) else pet_names_male)
        elif species == "Собака":
            breed = random.choice(dog_breeds)
            name = random.choice(pet_names_female if random.choice([True, False]) else pet_names_male)
        else:
            breed = "Декоративный"
            name = fake.first_name_male() if random.choice([True, False]) else fake.first_name_female()
        
        pet = Pet(
            owner_id=owner.id,
            name=name,
            species=species,
            breed=breed,
            birth_year=random.randint(2015, 2023),
            medical_notes=random.choice([
                "Здоров",
                "Аллергия на курицу",
                "Хроническое заболевание почек",
                "После операции",
                "Требуется особый уход",
                "Диабет, требуется инсулин",
                "Пищевая аллергия",
                "Проблемы с суставами",
                None,
                None
            ])
        )
        pets.append(pet)
        db.session.add(pet)
    
    db.session.commit()
    print(f"✅ Создано {len(pets)} питомцев")
    return pets

def link_doctors_to_services(doctors, services):
    """Связываем врачей с услугами которые они оказывают"""
    print("\nСвязывание врачей с услугами...")
    
    # Распределяем услуги по специализациям
    specialization_services = {
        "Терапевт": ["consultation", "vaccination", "procedure", "analysis"],
        "Хирург": ["consultation", "surgery"],
        "Дерматолог": ["consultation", "procedure", "analysis"],
        "Кардиолог": ["consultation", "analysis"],
        "Офтальмолог": ["consultation", "procedure"]
    }
    
    for doctor in doctors:
        # Фильтруем услуги по специализации врача
        if doctor.specialization in specialization_services:
            categories = specialization_services[doctor.specialization]
            # Выбираем услуги нужных категорий
            available_services = [s for s in services if s.category in categories]
            
            # Выбираем 5-8 случайных услуг из доступных
            num_services = min(random.randint(5, 8), len(available_services))
            if available_services:
                doctor_services = random.sample(available_services, num_services)
                doctor.services.extend(doctor_services)
    
    db.session.commit()
    print("✅ Врачи связаны с услугами")

def generate_visits(pets, doctors, services):
    """Генерация записей на прием"""
    print("\nГенерация визитов...")
    
    visits = []
    
    # Генерируем 40 визитов (больше для наглядности)
    for i in range(40):
        pet = random.choice(pets)
        doctor = random.choice(doctors)
        
        # Случайная дата (прошлые и будущие визиты)
        days_offset = random.randint(-90, 60)  # от 90 дней назад до 60 дней вперед
        visit_date = datetime.now() + timedelta(days=days_offset)
        
        # Время приема (рабочие часы 9:00-18:00)
        hour = random.randint(9, 17)
        minute = random.choice([0, 15, 30, 45])
        visit_time = visit_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        # Статус зависит от даты
        if visit_time < datetime.now() - timedelta(hours=2):
            status = random.choices(['completed', 'cancelled'], weights=[0.85, 0.15])[0]
        else:
            status = 'scheduled'
        
        # Создаем визит
        visit = Visit(
            pet_id=pet.id,
            doctor_id=doctor.id,
            scheduled_datetime=visit_time,
            status=status,
            notes=fake.text(max_nb_chars=100) if status == 'completed' else None,
            created_at=visit_time - timedelta(days=random.randint(1, 10))
        )
        visits.append(visit)
        db.session.add(visit)
        db.session.flush()
        
        # Добавляем услуги к визиту (1-4 услуги)
        # Выбираем услуги, которые доступны у этого врача
        available_services = doctor.services
        if available_services:
            visit_services_count = random.randint(1, min(4, len(available_services)))
            selected_services = random.sample(available_services, visit_services_count)
            
            for service in selected_services:
                quantity = random.randint(1, 2) if service.category in ['procedure', 'analysis'] else 1
                visit_service = VisitService(
                    visit_id=visit.id,
                    service_id=service.id,
                    quantity=quantity,
                    price_at_visit=service.price
                )
                db.session.add(visit_service)
    
    db.session.commit()
    print(f"✅ Создано {len(visits)} визитов")
    return visits

def generate_sample_visits_for_demo(pets, doctors, services):
    """Генерация специальных визитов для демонстрации на защите"""
    print("\nГенерация демонстрационных визитов...")
    
    # Выбираем несколько питомцев для демонстрации
    demo_pets = pets[:5]
    
    # Создаем специальные визиты с интересными историями
    demo_cases = [
        {
            'pet': demo_pets[0],
            'doctor': [d for d in doctors if d.specialization == 'Терапевт'][0],
            'date': datetime.now() + timedelta(days=2, hours=10),
            'services': ['Первичный осмотр терапевта', 'Вакцинация от бешенства'],
            'notes': 'Плановый осмотр и вакцинация'
        },
        {
            'pet': demo_pets[1],
            'doctor': [d for d in doctors if d.specialization == 'Хирург'][0],
            'date': datetime.now() - timedelta(days=5, hours=14),
            'services': ['Консультация хирурга', 'Кастрация кота'],
            'notes': 'Успешно проведена операция, животное чувствует себя хорошо'
        },
        {
            'pet': demo_pets[2],
            'doctor': [d for d in doctors if d.specialization == 'Дерматолог'][0],
            'date': datetime.now() + timedelta(days=7, hours=11),
            'services': ['Консультация дерматолога', 'Анализ кожи'],
            'notes': 'Запланирован осмотр при аллергии'
        },
    ]
    
    for case in demo_cases:
        # Находим услуги по названиям
        selected_services = []
        for service_name in case['services']:
            service = Service.query.filter(Service.name.contains(service_name.split()[0])).first()
            if service:
                selected_services.append(service)
        
        if selected_services:
            visit = Visit(
                pet_id=case['pet'].id,
                doctor_id=case['doctor'].id,
                scheduled_datetime=case['date'],
                status='scheduled' if case['date'] > datetime.now() else 'completed',
                notes=case['notes'],
                created_at=case['date'] - timedelta(days=3)
            )
            db.session.add(visit)
            db.session.flush()
            
            for service in selected_services:
                visit_service = VisitService(
                    visit_id=visit.id,
                    service_id=service.id,
                    quantity=1,
                    price_at_visit=service.price
                )
                db.session.add(visit_service)
    
    db.session.commit()
    print("✅ Созданы демонстрационные визиты")

def main():
    """Основная функция генерации данных"""
    print("=" * 60)
    print("       ГЕНЕРАЦИЯ ТЕСТОВЫХ ДАННЫХ ДЛЯ ВЕТКЛИНИКИ")
    print("=" * 60)
    
    with app.app_context():
        # Проверяем, есть ли уже данные
        user_count = User.query.count()
        if user_count > 1:  # Учитываем admin из init_db.py
            print(f"\n⚠️  В базе уже есть данные ({user_count} пользователей)")
            print("Удалить старые данные и сгенерировать новые? (y/n)")
            response = input().strip().lower()
            if response != 'y':
                print("Генерация отменена")
                return
            
            # Удаляем все данные
            print("Удаление старых данных...")
            VisitService.query.delete()
            Visit.query.delete()
            Pet.query.delete()
            Client.query.delete()
            Doctor.query.delete()
            Service.query.delete()
            User.query.delete()
            db.session.commit()
            print("Старые данные удалены")
        
        print("\nНачинаем генерацию данных...")
        
        # Генерируем данные
        services = generate_services()
        users, doctors, clients = generate_users()
        pets = generate_pets(clients)
        link_doctors_to_services(doctors, services)
        visits = generate_visits(pets, doctors, services)
        generate_sample_visits_for_demo(pets, doctors, services)
        
        print("\n" + "=" * 60)
        print("✅ ДАННЫЕ УСПЕШНО СГЕНЕРИРОВАНЫ!")
        print("=" * 60)
        
        # Выводим итоговую статистику
        print("\n📊 ИТОГОВАЯ СТАТИСТИКА:")
        print("━" * 40)
        print(f"• Услуг: {Service.query.count()}")
        print(f"• Пользователей: {User.query.count()}")
        print(f"  ├─ Администраторов: {User.query.filter_by(role='admin').count()}")
        print(f"  ├─ Врачей: {User.query.filter_by(role='doctor').count()}")
        print(f"  └─ Клиентов: {User.query.filter_by(role='client').count()}")
        print(f"• Питомцев: {Pet.query.count()}")
        print(f"• Визитов: {Visit.query.count()}")
        print(f"  ├─ Запланировано: {Visit.query.filter_by(status='scheduled').count()}")
        print(f"  ├─ Завершено: {Visit.query.filter_by(status='completed').count()}")
        print(f"  └─ Отменено: {Visit.query.filter_by(status='cancelled').count()}")
        print(f"• Услуг в визитах: {VisitService.query.count()}")
        
        # Примеры данных для демонстрации
        print("\n👨‍⚕️ ВРАЧИ (примеры):")
        print("━" * 40)
        for doctor in Doctor.query.limit(3).all():
            service_count = len(doctor.services)
            print(f"• {doctor.user.full_name} - {doctor.specialization} ({service_count} услуг)")
        
        print("\n🐾 ПИТОМЦЫ (примеры):")
        print("━" * 40)
        for pet in Pet.query.limit(3).all():
            owner = Client.query.get(pet.owner_id)
            print(f"• {pet.name} ({pet.species}, {pet.breed}) - Владелец: {owner.user.full_name}")
        
        print("\n🔑 ТЕСТОВЫЕ АККАУНТЫ ДЛЯ ВХОДА:")
        print("━" * 40)
        print("Администратор:  admin1 / admin123")
        print("Врач:          doc1 / doctor123")
        print("Клиент:        client1 / client123")
        
        print("\n🚀 Запустите приложение: python run.py")
        print("🌐 Откройте в браузере: http://localhost:5000")
        print("=" * 60)

if __name__ == '__main__':
    main()