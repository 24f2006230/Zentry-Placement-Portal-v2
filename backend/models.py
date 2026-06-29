import datetime
from datetime import date
from config import db

# Models for the Portal
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    student = db.relationship('Students', backref='user', uselist=False)
    company = db.relationship('Companies', backref='user', uselist=False)
    admin = db.relationship('Admin', backref='user', uselist=False)

class Admin(db.Model):
    __tablename__ = 'admin'
    id = db.Column(db.Integer,db.ForeignKey('user.id'), primary_key=True)

class Students(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    fname = db.Column(db.String(100), nullable=False)
    lname= db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(12), unique=True, nullable=False)
    dob = db.Column(db.Date, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    cv_filename = db.Column(db.String(200), nullable=True)
    skills = db.Column(db.String(200), nullable=True)
    experience = db.Column(db.String(200), nullable=True)
    education = db.Column(db.String(200), nullable=True)
    blacklisted=db.Column(db.String(20),nullable=False,default='no')


class Companies(db.Model):
    __tablename__ = 'companies'
    id = db.Column(db.Integer, db.ForeignKey('user.id'),primary_key=True, nullable=False)
    name=db.Column(db.String(100),nullable=False)
    contact=db.Column(db.String(12),unique=True,nullable=False)
    website=db.Column(db.String(120),unique=True,nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    hr_name=db.Column(db.String(100),nullable=False)
    industry=db.Column(db.String(100),nullable=False)
    approval_status=db.Column(db.String(20),nullable=False,default='pending')
    blacklisted=db.Column(db.String(20),nullable=False,default='no')
    job_posting_status=db.Column(db.String(20),nullable=False,default='active')

    
class Applications(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Pending')
    date= db.Column(db.Date, nullable=False,default=date.today)
    drive_id = db.Column(db.Integer, db.ForeignKey('drives.id'), nullable=False)
    job_title=db.Column(db.String(100),nullable=False)
    feedback=db.Column(db.Text, nullable=True)
    ol_filename = db.Column(db.String(200), nullable=True)


    student = db.relationship('Students', backref=db.backref('applications', cascade="all, delete-orphan"))
    company = db.relationship('Companies', backref=db.backref('applications', cascade="all, delete-orphan"))
    drive = db.relationship('Drives', backref=db.backref('applications', cascade="all, delete-orphan"))
 
class Drives(db.Model):
    __tablename__ = 'drives'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    deadline = db.Column(db.Date, nullable=False)
    position_id = db.Column(db.Integer, db.ForeignKey('positions.id'), nullable=False)
    status_of_drive = db.Column(db.String(20), nullable=False, default='upcoming')
    eligibility_criteria = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    salary_range = db.Column(db.String(50), nullable=False)
    experience= db.Column(db.String(50), nullable=False)
    skills= db.Column(db.String(200), nullable=False)
    approval_status=db.Column(db.String(20) , nullable=False , default='pending')

    position = db.relationship('Positions', backref=db.backref('drives', cascade="all, delete-orphan"))
    company = db.relationship('Companies', backref=db.backref('drives', cascade="all, delete-orphan"))


class Positions(db.Model):
    __tablename__ = 'positions'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=False)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reminder_id= db.Column(db.Integer, db.ForeignKey('reminder.id'), nullable=True)
    message = db.Column(db.String(255), nullable=False) 
    is_read = db.Column(db.Boolean, default=False)
    date_created = db.Column(db.DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('drives.id'), nullable=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=True)

    drive = db.relationship('Drives', backref=db.backref('notifications', cascade="all, delete-orphan"), lazy=True)
    student = db.relationship('Students', backref=db.backref('notifications', cascade="all, delete-orphan"), lazy=True)
    company = db.relationship('Companies', backref=db.backref('notifications', cascade="all, delete-orphan"), lazy=True)

class Reminder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('drives.id'), nullable=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=True)

    drive = db.relationship('Drives', backref=db.backref('reminders', cascade="all, delete-orphan"), lazy=True)
    student = db.relationship('Students', backref=db.backref('reminders', cascade="all, delete-orphan"), lazy=True)
    company = db.relationship('Companies', backref=db.backref('reminders', cascade="all, delete-orphan"), lazy=True)

class Interview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    round_name = db.Column(db.String(100), nullable=False) 
    date = db.Column(db.DateTime, nullable=False) 
    meeting_link = db.Column(db.String(255), nullable=True) 
    status = db.Column(db.String(20), default='Scheduled') 
    feedback = db.Column(db.Text, nullable=True)
    note = db.Column(db.Text, nullable=True) 

    application = db.relationship('Applications', backref=db.backref('interviews', lazy=True))