from app import create_app
flask_app, api = create_app()
celery_app = flask_app.extensions["celery"]
