import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'vetpost-secret-key-2024')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///vetclinic.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False