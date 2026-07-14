from flask import Flask
app=None
from flask_restful import Api
from flask_jwt_extended import JWTManager , current_user
from config import Config
from config import db
from models import *
from werkzeug.security import generate_password_hash
from api import *
from flask_cors import CORS
from celery import Celery
from celery.schedules import crontab
from extensions import cache

def celery_init_app(app):
    celery = Celery(
        app.import_name,
        backend=app.config.get('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/0'),
        broker=app.config.get('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/0')
    )
    celery.conf.update(
        timezone='Asia/Kolkata',
        enable_utc=True,
        broker_connection_retry_on_startup=True
    )
    celery.conf.beat_schedule = {
    'send-daily-interview-reminders': {
        'task': 'tasks.send_interview_reminder_email',
        'schedule': crontab(hour=8, minute=0),
    },
    'send-monthly-admin-report': {
            'task': 'tasks.send_monthly_admin_report',
            'schedule': crontab(day_of_month='1', hour=9, minute=0),
        },
    'cleanup-old-csv-exports': {
            'task': 'tasks.clean_old_csv_files',
            'schedule': crontab(hour=2, minute=0), 
        },
    'close_drives_with_deadlines_crossed': {
            'task': 'tasks.closeDrives',
            'schedule': crontab(hour=0, minute=0), 
        },
}

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    celery.set_default()
    return celery

def create_app():
    app=Flask(__name__)
    app.debug=True
    app.config.from_object(Config)
    app.extensions["celery"] = celery_init_app(app)
    CORS(app, 
     resources={r"/*": {"origins": "http://localhost:5173"}}, 
     allow_headers=["Content-Type", "Authorization"], 
     supports_credentials=True
)
    api = Api(app)
    db.init_app(app)
    app.app_context().push()
    cache.init_app(app, config={
        'CACHE_TYPE': app.config['CACHE_TYPE'],
        'CACHE_REDIS_URL': app.config['CACHE_REDIS_URL'],
        'CACHE_DEFAULT_TIMEOUT': app.config['CACHE_DEFAULT_TIMEOUT']
    })
    jwt = JWTManager(app)
    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        identity = jwt_data["sub"]
        return User.query.filter_by(id=int(identity)).first()
    return app ,api

app,api=create_app()
api.add_resource(StudentAPI, '/student/register')
api.add_resource(StudentAPI ,'/student/details',endpoint='student_details')
api.add_resource(AllList ,'/admin/<string:obj>',endpoint='all_lists')
api.add_resource(Login, '/login')
api.add_resource(CompanyAPI,'/company/details',endpoint='company_details')
api.add_resource(CompanyAPI ,'/company/register')             
api.add_resource(Validation, '/validate')
api.add_resource(Drive, '/drives/<string:status>/<int:company_id>','/drives/<string:status>', endpoint='drives_by_status')
api.add_resource(Drive, '/drive/<int:drive_id>', endpoint='single_drive')
api.add_resource(Drive ,'/drive/create-drive' ,'/drive/<int:drive_id>/update','/drive/<int:drive_id>/delete')
api.add_resource(Action, '/admin/action')
api.add_resource(Pending, '/admin/pending/<string:obj>','/company/drive/active')
api.add_resource(Position,'/positions')
api.add_resource(Blacklist,'/user/blacklist')
api.add_resource(Counter,'/counts')
api.add_resource(Search,'/search')
api.add_resource(StudentProfile,'/student/profile/<int:student_id>','/student/profile/update/<int:student_id>')
api.add_resource(CompanyProfile,'/company/profile/<int:company_id>' ,'/company/profile/update/<int:company_id>','/company/profile')
api.add_resource(ApplicationsAPI ,'/applications/delete','/applications/<int:app_id>/status','/applications/apply','/applications/student/<int:student_id>',
                 '/applications/company/<int:company_id>','/applications/<int:application_id>','/applications/drive/<int:drive_id>')
api.add_resource(ReminderAPI,'/reminders/set','/reminders/<int:student_id>')
api.add_resource(Interviews,'/interview/schedule','/interview/scheduled','/interview/complete')
api.add_resource(Notifications,'/notifications/student/<int:studentId>','/notifications/company/<int:companyId>','/notifications/read','/notifications/delete')
api.add_resource(CSVExportAPI, '/export/csv/student/<int:user_id>','/export/csv/drive/<int:drive_id>')
api.add_resource(DownloadCSVAPI, '/download/<string:filename>')

@app.errorhandler(404)
def resource_not_found(e):
    return jsonify({
        "error": "Not Found",
        "message": "The requested API endpoint does not exist."
    }), 404

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        admin_exists = User.query.filter_by(id=1).first()
        if not admin_exists:
            password_hash = generate_password_hash('admin123')
            new_user = User(id=1, username='admin', password_hash=password_hash,role='admin')
            db.session.add(new_user)
            db.session.commit()
    app.run(debug=True)
