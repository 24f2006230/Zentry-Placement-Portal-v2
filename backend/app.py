from flask import Flask

app=None
from flask_restful import Api
from flask_jwt_extended import JWTManager , current_user
from config import Config
from config import db
from models import admin
from werkzeug.security import generate_password_hash
from api import *
from flask_cors import CORS

def create_app():
    app=Flask(__name__)
    app.debug=True
    app.config.from_object(Config)
    CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}})
    api = Api(app)
    db.init_app(app)
    app.app_context().push()
    jwt = JWTManager(app)
    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        identity = jwt_data["sub"]
        return user.query.filter_by(id=int(identity)).first()
    return app ,api

app,api=create_app()
api.add_resource(Student, '/student/register','/student/<string:username>')
api.add_resource(Login, '/login')
api.add_resource(Company,'/company/details','/company/register')
api.add_resource(Validation, '/validate')
api.add_resource(Drive,'/drives/<string:status>','/company-dashboard/create-drive')
api.add_resource(Action, '/admin/action')
api.add_resource(Pending, '/admin/pending/<string:obj>')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        admin_exists = admin.query.filter_by(id=1).first()
        if not admin_exists:
            password_hash = generate_password_hash('admin123')
            new_user = user(id=1, username='admin', password_hash=password_hash,role='admin')
            db.session.add(new_user)
            new_admin = admin(id=1)
            db.session.add(new_admin)
            db.session.commit()
    app.run(debug=True)
