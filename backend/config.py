from flask_sqlalchemy import SQLAlchemy
import os
db = SQLAlchemy()
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
class Config:
    UPLOAD_FOLDER = 'static/cvs'
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    SECRET_KEY = 'secretkey'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///Zentry.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    CV_FOLDER = os.path.join(UPLOAD_FOLDER, 'cv')
    OFFER_FOLDER = os.path.join(UPLOAD_FOLDER, 'offerletter')