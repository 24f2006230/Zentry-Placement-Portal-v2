from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
class Config:
    UPLOAD_FOLDER = 'static/cvs'
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    SECRET_KEY = 'secretkey'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///Zentry.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False