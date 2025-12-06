from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from . import app
from .models import db, User, Client, Pet
from werkzeug.security import generate_password_hash, check_password_hash

# Страница входа
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('✅ Вы успешно вошли в систему!', 'success')
            return redirect(url_for('index'))
        else:
            flash('❌ Неверное имя пользователя или пароль', 'error')
    
    return render_template('login.html')

# Выход
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('👋 Вы вышли из системы', 'info')
    return redirect(url_for('index'))

# Регистрация
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        # Проверяем, существует ли пользователь
        if User.query.filter_by(username=username).first():
            flash('❌ Пользователь с таким именем уже существует', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('❌ Пользователь с таким email уже существует', 'error')
            return redirect(url_for('register'))
        
        # Создаем нового пользователя
        user = User(
            username=username,
            email=email,
            full_name=full_name,
            phone=phone,
            role='client'
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.flush()  # Получаем ID пользователя
        
        # Создаем клиента
        client = Client(id=user.id)
        db.session.add(client)
        
        db.session.commit()
        
        # Автоматически входим
        login_user(user)
        flash('🎉 Регистрация прошла успешно! Добро пожаловать!', 'success')
        return redirect(url_for('index'))
    
    return render_template('register.html')

# API для быстрой регистрации из формы записи
@app.route('/api/quick_register', methods=['POST'])
def quick_register():
    data = request.get_json()
    
    full_name = data.get('full_name')
    email = data.get('email')
    phone = data.get('phone')
    pet_name = data.get('pet_name')
    pet_species = data.get('pet_species')
    
    # Генерируем имя пользователя из email
    username = email.split('@')[0]
    base_username = username
    
    # Проверяем уникальность имени пользователя
    counter = 1
    while User.query.filter_by(username=username).first():
        username = f"{base_username}{counter}"
        counter += 1
    
    # Генерируем временный пароль
    import random
    import string
    temp_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    
    # Создаем пользователя
    user = User(
        username=username,
        email=email,
        full_name=full_name,
        phone=phone,
        role='client'
    )
    user.set_password(temp_password)
    
    db.session.add(user)
    db.session.flush()
    
    # Создаем клиента
    client = Client(id=user.id)
    db.session.add(client)
    
    # Создаем питомца
    pet = Pet(
        owner_id=user.id,
        name=pet_name,
        species=pet_species,
        breed='Не указана'
    )
    db.session.add(pet)
    
    db.session.commit()
    
    # Автоматически входим
    login_user(user)
    
    return jsonify({
        'success': True,
        'message': 'Аккаунт создан успешно!',
        'user_id': user.id,
        'pet_id': pet.id,
        'username': username,
        'temp_password': temp_password
    })

# Личный кабинет
@app.route('/profile')
@login_required
def profile():
    # Получаем питомцев пользователя
    pets = Pet.query.filter_by(owner_id=current_user.id).all()
    
    # Получаем визиты пользователя
    from .models import Visit
    visits = Visit.query.join(Pet).filter(Pet.owner_id == current_user.id)\
        .order_by(Visit.scheduled_datetime.desc()).limit(10).all()
    
    return render_template('profile.html', pets=pets, visits=visits)

# Добавление питомца
@app.route('/add_pet', methods=['POST'])
@login_required
def add_pet():
    name = request.form.get('name')
    species = request.form.get('species')
    breed = request.form.get('breed')
    birth_year = request.form.get('birth_year')
    
    pet = Pet(
        owner_id=current_user.id,
        name=name,
        species=species,
        breed=breed,
        birth_year=birth_year
    )
    
    db.session.add(pet)
    db.session.commit()
    
    flash(f'🐾 Питомец {name} успешно добавлен!', 'success')
    return redirect(url_for('profile'))