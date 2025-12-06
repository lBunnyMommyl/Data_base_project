from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# Связующая таблица для многие-ко-многим: Врачи ↔ Услуги
doctor_service = db.Table('doctor_service',
    db.Column('doctor_id', db.Integer, db.ForeignKey('doctors.id'), primary_key=True),
    db.Column('service_id', db.Integer, db.ForeignKey('services.id'), primary_key=True)
)

# Связующая таблица для многие-ко-многим: Визиты ↔ Услуги
class VisitService(db.Model):
    __tablename__ = 'visit_services'
    id = db.Column(db.Integer, primary_key=True)
    visit_id = db.Column(db.Integer, db.ForeignKey('visits.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    price_at_visit = db.Column(db.Float, nullable=False)
    
    # Связи
    visit = db.relationship('Visit', back_populates='visit_services')
    service = db.relationship('Service')

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'doctor', 'client'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Проверка пароля
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    # Полиморфные связи
    doctor = db.relationship('Doctor', back_populates='user', uselist=False, cascade='all, delete-orphan')
    client = db.relationship('Client', back_populates='user', uselist=False, cascade='all, delete-orphan')

class Doctor(db.Model):
    __tablename__ = 'doctors'
    id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    specialization = db.Column(db.String(100), nullable=False)
    room_number = db.Column(db.String(10))
    work_schedule = db.Column(db.Text)  # JSON-like: "Пн 09:00-18:00, Вт 10:00-19:00..."
    
    # Связи
    user = db.relationship('User', back_populates='doctor')
    visits = db.relationship('Visit', back_populates='doctor')
    services = db.relationship('Service', secondary=doctor_service, back_populates='doctors')

class Client(db.Model):
    __tablename__ = 'clients'
    id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    address = db.Column(db.Text)
    
    # Связи
    user = db.relationship('User', back_populates='client')
    pets = db.relationship('Pet', back_populates='owner', cascade='all, delete-orphan')

class Pet(db.Model):
    __tablename__ = 'pets'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(50), nullable=False)  # 'cat', 'dog', etc.
    breed = db.Column(db.String(100))
    birth_year = db.Column(db.Integer)
    medical_notes = db.Column(db.Text)
    
    # Связи
    owner = db.relationship('Client', back_populates='pets')
    visits = db.relationship('Visit', back_populates='pet', cascade='all, delete-orphan')

class Service(db.Model):
    __tablename__ = 'services'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    duration_minutes = db.Column(db.Integer, default=30)
    category = db.Column(db.String(50))  # 'vaccination', 'surgery', 'consultation'
    
    # Связи
    doctors = db.relationship('Doctor', secondary=doctor_service, back_populates='services')
    visit_services = db.relationship('VisitService', back_populates='service')

class Visit(db.Model):
    __tablename__ = 'visits'
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    scheduled_datetime = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='scheduled')  # 'scheduled', 'completed', 'cancelled'
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связи
    pet = db.relationship('Pet', back_populates='visits')
    doctor = db.relationship('Doctor', back_populates='visits')
    visit_services = db.relationship('VisitService', back_populates='visit', cascade='all, delete-orphan')
    
    @property
    def total_price(self):
        return sum(vs.price_at_visit * vs.quantity for vs in self.visit_services)