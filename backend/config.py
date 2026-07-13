from flask_sqlalchemy import SQLAlchemy
import os
from datetime import timedelta

db = SQLAlchemy()
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
class Config:
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    SECRET_KEY = '0957849db5550439a9b7b0e4227f43727a25da0eb2893996e4af4746bfaecf87'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///Zentry.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    CV_FOLDER = os.path.join(UPLOAD_FOLDER, 'cv')
    OFFER_FOLDER = os.path.join(UPLOAD_FOLDER, 'offerletter')
    CACHE_TYPE = 'RedisCache'
    CACHE_REDIS_URL = 'redis://127.0.0.1:6379/0'
    CACHE_DEFAULT_TIMEOUT = 300
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=1)