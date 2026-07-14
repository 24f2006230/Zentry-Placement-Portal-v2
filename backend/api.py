from tasks import *
from extensions import cache
import os
from flask_restful import Resource
from flask import jsonify , make_response, request,current_app,send_from_directory
from models import *
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required,  current_user ,get_jwt_identity
import re
import os
from datetime import datetime

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_url_cache_key():
    path = request.path
    query_args = request.query_string.decode('utf-8') 
    if query_args:
        return f"{path}?{query_args}"
    return path

class Validation(Resource):
    def post(self):
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        cemail = data.get('cemail')
        contact = data.get('contact')
        website = data.get('website')
        current_company_id = data.get('current_company_id')
        current_student_id = data.get('current_student_id')
        dob_str=data.get('dob')

        message = {}

        if username:
            if User.query.filter_by(username=username).first():
                message["usernameError"] = "Username already exists"
            else:
                message["usernameError"] = "Username available"

        if email:
            if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
                message["emailError"] = "Please enter a valid email address"
            else:
                student_email_query = Students.query.filter_by(email=email)
                company_email_query = Companies.query.filter_by(email=email)
                if current_student_id:
                    student_email_query = student_email_query.filter(Students.id != current_student_id)
                
                if student_email_query.first() or company_email_query.first():
                    message["emailError"] = "Email already exists"
        if cemail:
            if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', cemail):
                message["emailError"] = "Please enter a valid email address"
            else:
                company_email_query = Companies.query.filter_by(email=cemail)
                student_email_query = Students.query.filter_by(email=cemail)
                if current_company_id:
                    company_email_query = company_email_query.filter(Companies.id != current_company_id)
                if company_email_query.first() or student_email_query.first():
                    message["cemailError"] = "Email already exists"
                
        if contact:
            if not re.match(r'^\d{10}$', contact):
                message["contactError"] = "Please enter a valid 10-digit contact number"
            else:
                student_contact_query = Students.query.filter_by(contact=contact)
                if current_student_id:
                    student_contact_query = student_contact_query.filter(Students.id != current_student_id)
                
                if student_contact_query.first():
                    message["contactError"] = "Contact number already exists"
                else:
                    comp_contact_query = Companies.query.filter_by(contact=contact)
                    if current_company_id:
                        comp_contact_query = comp_contact_query.filter(Companies.id != current_company_id)
                    
                    if comp_contact_query.first():
                        message["contactError"] = "Contact number already exists"

        if website:
            comp_website_query = Companies.query.filter_by(website=website)
            if 'wwww.' and '.' not in website:
                message["websiteError"]="Invalid Website"
            if current_company_id:
                comp_website_query = comp_website_query.filter(Companies.id != current_company_id)
            
            if comp_website_query.first():
                message["websiteError"] = "Website already exists"
        
        dob_str = data.get('dob')
        if dob_str:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            if dob > datetime.today().date():
                message["dobError"] = "Date of birth cannot be in the future"
            age = (datetime.today().date() - dob).days / 365.25
            if age < 15 or age > 80:
                message["dobError"] ="Please enter a valid age (15-80)"

        return make_response(jsonify(message), 200)
    
class StudentAPI(Resource):
    @jwt_required()
    def get(self):
        if current_user.role == 'student':
            student = Students.query.filter_by(id=current_user.id).first()
            user_obj = User.query.filter_by(id=current_user.id).first()
            if not student:
                return make_response(jsonify({"message": "Student not found"}), 404)
            student_data = {
            "id":user_obj.id,
            "username":user_obj.username,
            "fname": student.fname,
            "lname": student.lname,
            "dob": student.dob,
            "contact": student.contact,
            "email": student.email,
            "skills": student.skills,
            "experience": student.experience,
            "education": student.education,
            "status": student.blacklisted,
            "cv_filename":student.cv_filename
            }
            return make_response(jsonify({"student": student_data}), 200)

    
    def post(self):
        data = request.form
        username=data.get('username')
        if User.query.filter_by(username=username).first():
            return make_response(jsonify({"message": "Username already exists"}), 400)
        fname=data.get('fname')
        lname=data.get('lname')
        password_hash=generate_password_hash(data.get('password'))
        dob_string = data.get('dob')
        if not dob_string:
            return make_response(jsonify({"message": "Date of Birth is required"}), 400)
        try:
            dob = datetime.strptime(dob_string, "%Y-%m-%d").date()
        except ValueError:
            return make_response(jsonify({"message": "Invalid date format. Expected YYYY-MM-DD"}), 400)
        contact=data.get('contact')
        if not re.match(r'^\d{10}$', contact):
            return make_response(jsonify({"message": "Please enter a valid 10-digit contact number"}), 400)
        if Students.query.filter_by(contact=contact).first():
            return make_response(jsonify({"message": "Contact number already exists"}), 400)
        email=data.get('email')
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$',email):
            return make_response(jsonify({"message": "Please enter a valid email address"}), 400)
        if Students.query.filter_by(email=email).first():
            return make_response(jsonify({"message": "Email already exists"}), 400)
        filename = None
        if 'cv' in request.files:
            file = request.files['cv']
            if file and file.filename != '':
                cv_folder = current_app.config['CV_FOLDER']
                os.makedirs(cv_folder, exist_ok=True)
                filename = secure_filename(f"student_{username}_{file.filename}")
                file_path = os.path.join(cv_folder, filename)
                file.save(file_path)
        try:
            new_user = User(username=username, password_hash=password_hash, role='student')
            db.session.add(new_user)
            db.session.flush() 
            new_student = Students(id=new_user.id, fname=fname, lname=lname, dob=dob, contact=contact, email=email,cv_filename=filename)
            db.session.add(new_student)
            db.session.commit()
            cache.delete('/admin/students')
            cache.delete('/counts')
            return make_response(jsonify({"message": "Student created successfully"}), 201)
        
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Registration failed", "error": str(e)}), 400)
        
class CompanyAPI(Resource):
    @jwt_required()
    def get(self):
        if current_user.role == 'company':
            company = Companies.query.filter_by(id=current_user.id).first()
            user_obj = User.query.filter_by(id=current_user.id).first()
            if not company:
                return make_response(jsonify({"message": "Company not found"}), 404)
            company_data = {
            "id":user_obj.id,
            "username":user_obj.username,
            "name": company.name,
            "contact": company.contact,
            "website": company.website,
            "hr_name": company.hr_name,
            "industry": company.industry,
            "approval_status": company.approval_status,
            "job_posting_status": company.job_posting_status,
            }
            return make_response(jsonify({"company": company_data}), 200)
    def post(self):
        data=request.get_json()
        username=data.get('username')
        if User.query.filter_by(username=username).first():
            return make_response(jsonify({"message": "Username already exists"}), 400)
        name=data.get('name')
        password_hash=generate_password_hash(data.get('password'))
        contact=data.get('contact')
        industry=data.get('industry')
        if not re.match(r'^\d{10}$', contact):
            return make_response(jsonify({"message": "Please enter a valid 10-digit contact number"}), 400)
        if Companies.query.filter_by(contact=contact).first():
            return make_response(jsonify({"message": "Contact number already exists"}), 400)
        website=data.get('website')
        if Companies.query.filter_by(website=website).first():
            return make_response(jsonify({"message": "Website already exists"}), 400)
        hr_name=data.get('hr_name')
        cemail=data.get('cemail')
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$',cemail):
            return make_response(jsonify({"message": "Please enter a valid email address"}), 400)
        if Companies.query.filter_by(email=cemail).first():
            return make_response(jsonify({"message": "Email already exists"}), 400)
        try:
            new_user =User(username=username, password_hash=password_hash, role='company')
            db.session.add(new_user)
            db.session.flush() 
            new_company = Companies(id=new_user.id, name=name, contact=contact, website=website, hr_name=hr_name,email=cemail, industry=industry)
            db.session.add(new_company)
            db.session.commit()
            cache.delete('/admin/pending/companies')
            return make_response(jsonify({"message": "Company created successfully"}), 201)
            
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Registration failed", "error": str(e)}), 400)
    
class Login(Resource):
    def post(self):
        data=request.get_json()
        username=data.get('username')
        password=data.get('password')

        user_obj=User.query.filter_by(username=username).first()

        if not user_obj or not check_password_hash(user_obj.password_hash,password):
            return make_response(jsonify({"message": "Invalid credentials"}), 401)
        
        access_token=create_access_token(identity=str(user_obj.id),
                                         additional_claims={"role": user_obj.role}
        )
        response_data={
            "access_token": access_token,
            "role": user_obj.role
        }
        if user_obj.role == 'company':
            company_obj = Companies.query.filter_by(id=user_obj.id).first()
            if company_obj and company_obj.approval_status == 'pending':
                response_data["approval_status"] = 'pending'
            elif company_obj and company_obj.approval_status == 'rejected':
                response_data["approval_status"] = 'rejected'
            elif company_obj and company_obj.approval_status == 'approved':
                response_data["approval_status"] = 'approved'
            if company_obj and company_obj.blacklisted == 'yes':
                response_data["blacklisted"] = 'yes'
            elif company_obj and company_obj.blacklisted == 'no':
                response_data["blacklisted"] = 'no'
        elif user_obj.role == 'student':
            student_obj = Students.query.filter_by(id=user_obj.id).first()
            if student_obj and student_obj.blacklisted == 'yes':
                response_data["blacklisted"] = 'yes'
            elif student_obj.blacklisted == 'no':
                response_data["blacklisted"] = 'no'
        return make_response(jsonify(response_data), 200)
    
class Drive(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self, status=None, drive_id=None, company_id=None):
        if drive_id is not None:
            drive_obj = Drives.query.get(drive_id)
            if not drive_obj:
                return {"message": "Drive not found"}, 404
                
            return {
                "drive": {
                    "id": drive_obj.id,
                    "title": drive_obj.title,
                    "start_date": drive_obj.start_date.strftime("%Y-%m-%d") if drive_obj.start_date else "",
                    "deadline": drive_obj.deadline.strftime("%Y-%m-%d") if drive_obj.deadline else "",
                    "eligibility_criteria": drive_obj.eligibility_criteria,
                    "description": drive_obj.description,
                    "experience": drive_obj.experience,
                    "skills": drive_obj.skills,
                    "job_title": drive_obj.position.title if drive_obj.position else "",
                    "job_description": drive_obj.position.description if drive_obj.position else "",
                    "salary_range": drive_obj.salary_range,
                    "status_of_drive" : drive_obj.status_of_drive,
                    "approval_status": drive_obj.approval_status
                }
            }, 200

        if status in ['upcoming', 'active', 'closed']:
            result = []
            if company_id is not None:
                drives_list = Drives.query.filter_by(status_of_drive=status,company_id=company_id).all()
            else:
                drives_list = Drives.query.join(Companies, Drives.company_id == Companies.id).filter(Drives.status_of_drive == status,
                                                                                                     Drives.approval_status == 'approved',
                                                                                                     Companies.job_posting_status == 'active',
                                                                                                     Companies.blacklisted == 'no').all()    
            for drive in drives_list:
                company_obj = Companies.query.filter_by(id=drive.company_id).first()
                company_name = company_obj.name
                result.append({
                    "id": drive.id,
                    "title": drive.title,
                    "company_name": company_name,
                    "start_date": drive.start_date.strftime("%Y-%m-%d") if drive.start_date else "",
                    "deadline": drive.deadline.strftime("%Y-%m-%d") if drive.deadline else "",
                    "job_title": drive.position.title if drive.position else "",
                    "salary_range": drive.salary_range,
                    "eligibility_criteria": drive.eligibility_criteria,
                    "status_of_drive": drive.status_of_drive,
                    "approval_status" : drive.approval_status
                })
            return {"drives": result}, 200

        return {"message": "Invalid request endpoint parameters"}, 400
    
    @jwt_required()
    def put(self, drive_id):
        drive_obj = Drives.query.get(drive_id)
        if not drive_obj:
            return {"message": "Drive not found"}, 404

        data = request.get_json()
        job_title = data.get('job_title')
        job_description = data.get('job_description', '')

        try:
            existing_position = Positions.query.filter_by(title=job_title).first()
            if existing_position:
                position_id = existing_position.id
            else:
                new_position = Positions(title=job_title, description=job_description)
                db.session.add(new_position)
                db.session.commit()
                position_id = new_position.id
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to handle position updates", "error": str(e)}, 400

        try:
            drive_obj.title = data.get('title',drive_obj.title)
            drive_obj.position_id = position_id
            drive_obj.description = data.get('description', drive_obj.description)
            drive_obj.eligibility_criteria = data.get('eligibility_criteria', drive_obj.eligibility_criteria)
            drive_obj.experience = data.get('experience', drive_obj.experience)
            drive_obj.skills = data.get('skills', drive_obj.skills)
            drive_obj.salary_range = data.get('salary', drive_obj.salary_range)
            drive_obj.status_of_drive = data.get('status_of_drive', drive_obj.status_of_drive)
            if drive_obj.approval_status!='approved':
                drive_obj.approval_status = 'pending'

            if data.get('start_date'):
                drive_obj.start_date = datetime.strptime(data.get('start_date'), "%Y-%m-%d").date()
            if data.get('deadline'):
                drive_obj.deadline = datetime.strptime(data.get('deadline'), "%Y-%m-%d").date()
            db.session.commit()
            cache.delete('/admin/drives')
            cache.delete(f'/drives/active/{drive_obj.company_id}')
            cache.delete(f'/drives/upcoming/{drive_obj.company_id}')
            cache.delete(f'/drives/closed/{drive_obj.company_id}')
            cache.delete(f'/drive/{drive_obj.id}')
            cache.delete('/admin/pending/drives')
            cache.delete('/drives/active')
            cache.delete('/drives/pending')
            return {"message": "Drive updated successfully"}, 200

        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to update drive details", "error": str(e)}, 400
    
    @jwt_required()
    def delete(self,drive_id):
        drive=Drives.query.filter_by(id=drive_id).first()
        if drive:
            db.session.delete(drive)
            db.session.commit()
            cache.delete('/admin/drives')
            cache.delete(f'/drives/active/{drive.company_id}')
            cache.delete(f'/drives/upcoming/{drive.company_id}')
            cache.delete(f'/drives/closed/{drive.company_id}')
            cache.delete('/admin/pending/drives')
            cache.delete(f'/drive/{drive.id}')
            cache.delete('/counts')
            cache.delete('/drives/active')
            cache.delete('/drives/pending')
            return{"message": "Drive deleted successfully"}, 200
        else:
            return{"message": "Drive not found"}, 404
    
    @jwt_required()
    def post(self):
        if current_user.role != 'company':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        elif current_user.company.job_posting_status == 'inactive':
            return make_response(jsonify({"message": "Job posting Status is set to inactive"}), 403)
        data = request.get_json()
        title=data.get('title')
        job_title=data.get('job_title')
        description = data.get('description')
        job_description = data.get('job_description')
        eligibility_criteria = data.get('eligibility_criteria')
        skills=data.get('skills')
        salary=data.get('salary')
        experience=data.get('experience')
        drive_date_string = data.get('start_date')
        deadline_date_string = data.get('deadline')
        if drive_date_string>deadline_date_string:
            return make_response(jsonify({"message": "Start date cannot be after the deadline"}), 400)
        elif drive_date_string<datetime.now().strftime("%Y-%m-%d"):
            return make_response(jsonify({"message": "Start date cannot be in the past"}), 400)
        elif drive_date_string==deadline_date_string:
            return make_response(jsonify({"message": "Start date and deadline cannot be the same"}), 400)
        try:
            drive_date = datetime.strptime(drive_date_string, "%Y-%m-%d").date()
            deadline_date = datetime.strptime(deadline_date_string, "%Y-%m-%d").date()
        except ValueError:
            return make_response(jsonify({"message": "Invalid date format. Expected YYYY-MM-DD"}), 400)
        try:
            existing_position = Positions.query.filter_by(title=job_title).first()
            if existing_position:
                position_id = existing_position.id
            else:
                new_position = Positions(title=job_title, description=job_description)
                db.session.add(new_position)
                db.session.commit()
                cache.delete('/positions')
                position_id = new_position.id
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to handle position structure", "error": str(e)}, 400
        try:
            new_drive = Drives(company_id=current_user.id,position_id=position_id ,title=title, description=description,experience=experience,salary_range=salary,skills=skills, eligibility_criteria=eligibility_criteria, start_date=drive_date,deadline=deadline_date)
            db.session.add(new_drive)
            db.session.commit()
            cache.delete(f'/drives/upcoming/{new_drive.company_id}')
            cache.delete('/admin/pending/drives')
            return {"message": "Drive created successfully"}, 201
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to create drive"}, 400
        
class Action(Resource):
    @jwt_required()
    def post(self):
        if current_user.role != 'admin':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        data = request.get_json()
        company_id = data.get('company_id')
        drive_id = data.get('drive_id')
        action = data.get('action')
        feedback=data.get('feedback')
        if action not in ['approve', 'reject']:
            return make_response(jsonify({"message": "Invalid action"}), 400)
        try:
            if company_id:
                company = Companies.query.filter_by(id=company_id).first()
                if not company:
                    return make_response(jsonify({"message": "Company not found"}), 404)
                company.approval_status = 'approved' if action == 'approve' else 'rejected'
                db.session.commit()
                cache.delete('/admin/pending/companies')
                cache.delete('/admin/companies')
                cache.delete('/counts')
                notify_company.delay(company_id,action,feedback)
                return make_response(jsonify({"message": f"Company {action}d successfully"}), 200)
            elif drive_id:
                drive = Drives.query.filter_by(id=drive_id).first()
                if not drive:
                    return make_response(jsonify({"message": "Drive not found"}), 404)
                drive.approval_status = 'approved' if action == 'approve' else 'rejected'
                db.session.commit()
                cache.delete('/admin/pending/drives')
                cache.delete('/admin/drives')
                cache.delete(f'/drives/active/{drive.company_id}')
                cache.delete(f'/drives/upcoming/{drive.company_id}')
                cache.delete('/counts')
                cache.delete('/drives/active')
                cache.delete('/drives/upcoming')
                notify_company_drive(drive.id,action,feedback)
                return make_response(jsonify({"message": f"Drive {action}d successfully"}), 200)
            else:
                return make_response(jsonify({"message": "company_id or drive_id is required"}), 400)
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Action failed", "error": str(e)}), 400)
        
def notify_company_drive(drive_id,action,feedback):
    drive=Drives.query.filter_by(id=drive_id).first()
    if action=='approve':
        message=f"{drive.title} is Approved by the admin"
    elif action=='reject':
        message=f"{drive.title} is Rejected by the admin. Feedback:{feedback}"
    new_notificaton=Notification(message=message,drive_id=drive_id,company_id=drive.company_id)
    db.session.add(new_notificaton)
    db.session.commit()
    notify_company_for_drive.delay(drive_id,action,feedback)
    
class Pending(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self,obj):
        result = []
        if current_user.role != 'admin':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        if obj=='companies':
            companies_list = Companies.query.filter_by(approval_status='pending').all()
            for company in companies_list:
                user_obj = User.query.filter_by(id=company.id).first()
                username = user_obj.username if user_obj else "Unknown User"
                result.append({
                    "company_id": company.id,
                    "company_name": company.name,
                    "username": username,
                    "hr_name": company.hr_name,
                    "website": company.website,
                    "contact": company.contact
                })
            return make_response(jsonify({"companies": result}), 200)
        elif obj=='drives':
            drives_list = Drives.query.join(Companies, Drives.company_id == Companies.id).filter(Companies.blacklisted == 'no', Drives.approval_status == 'pending').all()
            for drive in drives_list:
                company_obj = Companies.query.filter_by(id=drive.company_id).first()
                company_name = company_obj.name if company_obj else "Unknown Company"
                result.append({
                    "id": drive.id,
                    "title": drive.title,
                    "company_name":company_name,
                    "start_date": drive.start_date.strftime("%Y-%m-%d"),
                    "deadline": drive.deadline.strftime("%Y-%m-%d"),
                    "eligibility_criteria": drive.eligibility_criteria,
                    "description": drive.description,
                    "experience": drive.experience,
                    "skills": drive.skills,
                    "job_title": drive.position.title,
                    "job_description": drive.position.description,
                    "salary_range": drive.salary_range

                    })
            return make_response(jsonify({"drives": result}), 200)
        else:
            return make_response(jsonify({"message": "Invalid object type"}), 400)
        
    @jwt_required()
    def post(self):
        data=request.get_json()
        drive_id=data.get('drive_id')
        drive=Drives.query.filter_by(id=drive_id).first()
        today = datetime.now().date()
        if not drive:
            return {"message": "Drive not found"}, 404
        if drive.approval_status=='pending':
            return{"message":"Drive is awaiting Admin approval"},400
        elif drive.approval_status=='rejected':
            return{"message":"Drive is rejected by Admin , edit Drive or delete and try again"},400
        if drive.start_date > today:
            return {"message": "Drive cannot be Activate before its scheduled date"}, 400
        else:
            drive.status_of_drive="active"
            send_reminder(drive_id)
            db.session.commit()
            cache.delete(f'/drives/active/{drive.company_id}')
            cache.delete(f'/drives/upcoming/{drive.company_id}')
            cache.delete('/admin/drives')
            cache.delete('/drives/active')
            cache.delete('/drives/upcoming')
            return {"message": "Drive activated successfully"}, 200
        
def send_reminder(drive_id):
    reminder_students=Reminder.query.filter_by(drive_id=drive_id).all()
    student_ids=[reminder.student_id for reminder in reminder_students]
    drive=Drives.query.filter_by(id=drive_id).first()
    message=f"{drive.title} drive at {drive.company.name} is now Active , you can now apply for this drive"
    for obj in reminder_students:
        new_notification=Notification(message=message,student_id=obj.student_id,company_id=obj.company_id,reminder_id=obj.id,drive_id=obj.drive_id)
        db.session.add(new_notification)
    db.session.commit()
    remind_students.delay(student_ids,drive_id)
    Reminder.query.filter_by(drive_id=drive_id).delete()
    db.session.commit()

class Position(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self):
        job_positions=Positions.query.all()
        result=[]
        if job_positions:
            for position in job_positions:
                result.append({
                    "id":position.id,
                    "job_title":position.title,
                })
            return make_response(jsonify({"data":result}),200)
        else:return  make_response(jsonify({"message":"No Job Positions found"}),404)

class Blacklist(Resource):
    @jwt_required()
    def post(self):
        data = request.get_json()
        username = data.get('username')
        status = data.get('status') 
        
        user_obj = User.query.filter_by(username=username).first()
        
        if not user_obj:
            return {"message": "User not found"}, 404
            
        if status == 'blacklist':
            if user_obj.role == 'student' and user_obj.student:
                user_obj.student.blacklisted = 'yes'
            elif user_obj.role == 'company' and user_obj.company:
                user_obj.company.blacklisted = 'yes'
                
        elif status == 'unblacklist':
            if user_obj.role == 'student' and user_obj.student:
                user_obj.student.blacklisted = 'no'
            elif user_obj.role == 'company' and user_obj.company:
                user_obj.company.blacklisted = 'no'
        else:
            return {"message": f"Invalid or missing action: {status}"}, 400

        db.session.commit()
        cache.delete('/admin/students')
        cache.delete('/admin/companies')
        cache.delete('/drives/active')
        cache.delete('/drives/upcoming')
        cache.delete('/admin/drives')
        cache.delete('/admin/applications')
        cache.delete('/counts')
        cache.delete('/admin/pending/drives')
        cache.delete(f'/applications/company/{current_user.id}')
        return {"message": f"Status successfully updated to {status}"}, 200
    
class AllList(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self,obj):
        result=[]
        if current_user.role != 'admin':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        if obj=='students':
            students_list = db.session.query(Students, User).join(User, Students.id == User.id).all()
            for student, user in students_list:
                result.append({
                    "id": student.id,
                    "fname":student.fname,
                    "lname":student.lname,
                    "username":user.username,
                    "contact":student.contact,
                    "email":student.email,
                    "dob":student.dob.strftime("%Y-%m-%d"),
                    "skills":student.skills,
                    "experience":student.experience,
                    "education":student.education,
                    "status":student.blacklisted
                })
            return make_response(jsonify({"students": result}), 200)
        elif obj=='companies':
            companies_list = Companies.query.filter_by(approval_status='approved').all()
            for company in companies_list:
                user_obj = User.query.filter_by(id=company.id).first()
                username = user_obj.username
                result.append({
                    "id": company.id,
                    "name":company.name,
                    "username":username,
                    "contact":company.contact,
                    "website":company.website,
                    "hr_name":company.hr_name,
                    "industry":company.industry,
                    "status":company.blacklisted
                })
            return make_response(jsonify({"companies": result}), 200)
        elif obj=='drives':
            drives_list = Drives.query.join(Companies, Drives.company_id == Companies.id).filter(Companies.blacklisted == 'no').all()
            for drive in drives_list:
                appscount=Applications.query.filter_by(drive_id=drive.id).count()
                result.append({
                    "id": drive.id,
                    "title": drive.title,
                    "company_name": drive.company.name,
                    "start_date": drive.start_date.strftime("%Y-%m-%d") if drive.start_date else "",
                    "deadline": drive.deadline.strftime("%Y-%m-%d") if drive.deadline else "",
                    "eligibility_criteria": drive.eligibility_criteria,
                    "description": drive.description,
                    "experience": drive.experience,
                    "skills": drive.skills,
                    "applications":appscount,
                    "job_title": drive.position.title if drive.position else "",
                    "job_description": drive.position.description if drive.position else "",
                    "salary_range": drive.salary_range,
                    "status_of_drive": drive.status_of_drive
                })
            return make_response(jsonify({"drives": result}), 200)
        elif obj=='applications':
            applications_list = Applications.query.join(Companies, Applications.company_id == Companies.id).filter(Companies.blacklisted == 'no').all()
            for application in applications_list:
                if application.student.blacklisted=='yes':
                    continue
                if application.company.blacklisted=='yes':
                    continue
                if application.drive.status_of_drive=='closed':
                    continue
                result.append({
                    "id": application.id,
                    "fname": application.student.fname,
                    "lname": application.student.lname,
                    "company_name": application.company.name,
                    "drive_title": application.drive.title,
                    "job_title": application.job_title,
                    "status": application.status
                })
            return make_response(jsonify({"applications": result}), 200)

class Counter(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self):
        if current_user.role != 'admin':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        student_count = Students.query.count()
        company_count = Companies.query.filter_by(approval_status='approved').count()
        drive_count = Drives.query.join(Companies, Drives.company_id == Companies.id).filter(Companies.blacklisted == 'no').count()
        application_count = Applications.query \
            .join(Companies, Applications.company_id == Companies.id) \
                .join(Students, Applications.student_id == Students.id) \
                    .filter(Companies.blacklisted == 'no',Students.blacklisted == 'no'
    ).count()
        return make_response(jsonify({
            "students": student_count,
            "companies": company_count,
            "drives": drive_count,
            "applications": application_count
        }), 200)

class Search(Resource):
    @jwt_required()
    def get(self):
        query = request.args.get('q', '')
        if not query:
            return make_response(jsonify({"message": "Search query is required"}), 400)
        
        students = Students.query.filter(
            (Students.fname.ilike(f'%{query}%')) | 
            (Students.lname.ilike(f'%{query}%')) | 
            (Students.email.ilike(f'%{query}%'))
        ).all()
        
        companies = Companies.query.filter(
            (Companies.name.ilike(f'%{query}%')) | 
            (Companies.website.ilike(f'%{query}%')) | 
            (Companies.industry.ilike(f'%{query}%'))
        ).all()
        
        drives = Drives.query.join(Positions).filter(
            (Drives.title.ilike(f'%{query}%')) |
            (Positions.title.ilike(f'%{query}%')) |
            (Drives.skills.ilike(f'%{query}%'))
        ).all()
        student_usernames=[User.query.filter_by(id=s.id).first().username for s in students]
        company_usernames=[User.query.filter_by(id=c.id).first().username for c in companies]

        results = {
            "students": [{"username": username, "id": s.id, "fname": s.fname, "lname": s.lname, "email": s.email,"is_blacklisted": s.blacklisted,"contact":s.contact} for s in students for username in student_usernames if User.query.filter_by(id=s.id).first().username == username],
            "companies": [{"username": username, "id": c.id, "name": c.name, "website": c.website,"is_blacklisted": c.blacklisted,"contact":c.contact ,"industry": c.industry} for c in companies for username in company_usernames if User.query.filter_by(id=c.id).first().username == username],
            "drives": [{"id": d.id, "title": d.title, "description": d.description ,"job_title": d.position.title ,"start_date": d.start_date.strftime('%Y-%m-%d'),"deadline": d.deadline.strftime('%Y-%m-%d'),'status_of_drive':d.status_of_drive} for d in drives]
        }
        
        return make_response(jsonify(results), 200)
    
class StudentProfile(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self, student_id):
        student = Students.query.filter_by(id=student_id).first()
        username=User.query.filter_by(id=student_id).first().username
        if not student:
            return make_response(jsonify({"message": "Student not found"}), 404)

        result = {
            "id": student.id,
            "fname": student.fname,
            "lname": student.lname,
            "email": student.email,
            "contact": student.contact,             
            "blacklisted": student.blacklisted,     
            "skills": student.skills,
            "experience": student.experience,
            "education": student.education,
            "dob": student.dob.isoformat() if student.dob else None,       
            "username": username,
            "cv_filename":student.cv_filename
        }
        
        return make_response(jsonify(result), 200)
    
    @jwt_required()
    def put(self, student_id):
        student = Students.query.filter_by(id=student_id).first()
        if not student:
            return make_response(jsonify({"message": "Student not found"}), 404)
        data = request.form
        student.fname = data.get('fname', student.fname)
        student.lname = data.get('lname', student.lname)
        student.email = data.get('email', student.email)
        student.contact = data.get('contact', student.contact)
        student.skills = data.get('skills', student.skills)
        student.experience = data.get('experience', student.experience)
        student.education = data.get('education', student.education)
        if data.get('dob'):
            try:
                student.dob = datetime.strptime(data.get('dob'), "%Y-%m-%d").date()
            except ValueError:
                return make_response(jsonify({"message": "Invalid date format. Expected YYYY-MM-DD"}), 400)
        if 'cv' in request.files:
            file = request.files['cv']
            if file and file.filename != '':
                cv_folder = current_app.config['CV_FOLDER']
                os.makedirs(cv_folder, exist_ok=True)
                filename = secure_filename(f"student_{student.id}_{file.filename}")
                file_path = os.path.join(cv_folder, filename)
                if student.cv_filename:
                    old_file_path = os.path.join(cv_folder, student.cv_filename)
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
            
                file.save(file_path)
                student.cv_filename = filename
        db.session.commit()
        cache.delete(f"/student/profile/{current_user.id}")
        cache.delete('/admin/students')
        drives=Drives.query.filter_by(approval_status='approved',status_of_drive='active')
        for drive in drives:
            cache.delete(f"/applications/drive/{drive.id}")
        return make_response(jsonify({"message": "Student profile updated successfully","cv_filename": student.cv_filename}), 200)
    
    @jwt_required()
    def delete(self, student_id):
        student = Students.query.filter_by(id=student_id).first()
        user = User.query.filter_by(id=student_id).first()
        if not student or not user:
            return make_response(jsonify({"message": "Student not found"}), 404)
        db.session.delete(student)
        db.session.delete(user)
        db.session.commit()
        cache.delete('/admin/students')
        cache.delete('/counts')
        cache.delete(f"/student/profile/{current_user.id}")
        return make_response(jsonify({"message": "Student profile deleted successfully"}), 200)
    
    
class CompanyProfile(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self, company_id):
        company = Companies.query.filter_by(id=company_id).first()
        username=User.query.filter_by(id=company_id).first().username
        if not company:
            return make_response(jsonify({"message": "Company not found"}), 404)

        result = {
            "id": company.id,
            "name": company.name,
            "contact": company.contact,
            "email":company.email,
            "website": company.website,
            "hr_name": company.hr_name,
            "industry": company.industry,
            "approval_status": company.approval_status,
            "blacklisted": company.blacklisted,
            "job_posting_status": company.job_posting_status,
            "username": username
        }
        
        return make_response(jsonify(result), 200)
    
    @jwt_required()
    def put(self, company_id):
        company = Companies.query.filter_by(id=company_id).first()
        if not company:
            return make_response(jsonify({"message": "Company not found"}), 404)
        data = request.get_json()
        company.name = data.get('name', company.name)
        company.contact = data.get('contact', company.contact)
        company.website = data.get('website', company.website)
        company.hr_name = data.get('hr_name', company.hr_name)
        company.email=data.get('email',company.email)
        company.industry = data.get('industry', company.industry)
        company.job_posting_status = data.get('job_posting_status', company.job_posting_status)
        db.session.commit()
        cache.delete(f"/company/profile/{company_id}")
        cache.delete("/drives/active")
        cache.delete("/drives/upcoming")
        return make_response(jsonify({"message": "Company profile updated successfully"}), 200)
    
    @jwt_required()
    def delete(self):
        company_id = get_jwt_identity()
        company = Companies.query.filter_by(id=company_id).first()
        user = User.query.filter_by(id=company_id).first()
    
        if not company or not user:
            return make_response(jsonify({"message": "Company not found"}), 404)
        
        db.session.delete(company)
        db.session.delete(user)
        db.session.commit()
        cache.delete('/admin/companies')
        cache.delete('/counts')
        cache.delete(f"/company/profile/{company_id}")
        cache.delete("/drives/active")
        cache.delete("/drives/upcoming")
        return make_response(jsonify({"message": "Company profile deleted successfully"}), 200)
    
def send_notification(status,app_id,feedback):
    application=Applications.query.filter_by(id=app_id).first()
    message=f"Your application for the position {application.drive.position.title} was {status}"
    new_notificaton=Notification(student_id=application.student_id,company_id=application.company_id,message=message,drive_id=application.drive_id)
    db.session.add(new_notificaton)
    db.session.commit()
    send_status_update_email.delay(
        student_email=application.student.email,
        student_name=f"{application.student.fname} {application.student.lname}",
        company_name=application.drive.company.name,
        job_title=application.drive.position.title,
        new_status=status,
        feedback=feedback,
        ol_filename=application.ol_filename
    )
class ApplicationsAPI(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self, student_id=None, company_id=None, application_id=None, drive_id=None):
        query = Applications.query
        if application_id:
            app = query.filter_by(id=application_id).first()
            return {"apps": app}, 200
        
        if student_id:
            query = query.filter_by(student_id=student_id)
        if company_id:
            query = query.filter_by(company_id=company_id)
        if drive_id:
            query = query.filter_by(drive_id=drive_id)
            
        apps = query.all()
        result = []
        for app in apps:
            if app.student.blacklisted=='yes':
                continue
            if app.company.blacklisted=='yes':
                continue
            result.append({
            "id": app.id,
            "student_fname": app.student.fname,
            "student_lname": app.student.lname,
            "student_contact": app.student.contact,
            "student_email": app.student.email,
            "student_dob": app.student.dob.strftime('%Y-%m-%d') if app.student.dob else None,
            "student_education": app.student.education,
            "student_skills": app.student.skills,
            "student_experience": app.student.experience,
            "company_name": app.company.name,
            "status": app.status,
            "date": app.date.strftime('%Y-%m-%d'),
            "drive_id": app.drive_id,
            "drive_title": app.drive.title,
            "job_title": app.job_title,
            "feedback":app.feedback,
            "cv_filename":app.student.cv_filename,
            "ol_filename":app.ol_filename,
            "status_of_drive": app.drive.status_of_drive
        })
        return {"apps": result}, 200
    @jwt_required()
    def post(self):
        data=request.get_json()
        student_id=data.get('student_id')
        drive_id=data.get('drive_id')

        if not student_id or not drive_id:
            return {"message": "Missing credentials"}, 400

        drive = Drives.query.get(drive_id)
        
        if not drive:
            return {"message": "Drive not found"}, 404

        existing_application = Applications.query.filter_by(student_id=student_id, drive_id=drive_id).first()
        
        if existing_application:
            return {"message": "Student has already applied to this drive"}, 400

        new_application = Applications(
            student_id=student_id,
            drive_id=drive_id,
            company_id=drive.company_id,
            job_title=drive.position.title
        )
        try:
            db.session.add(new_application)
            db.session.commit()
            cache.delete('/admin/applications')
            cache.delete('/counts')
            cache.delete(f'/applications/student/{student_id}')
            cache.delete(f'/applications/drive/{drive_id}')
            cache.delete(f'/applications/company/{drive.company_id}')
            cache.delete('/admin/applications')
            cache.delete('/admin/drives')
            cache.delete(f'/drive/{drive_id}')
            applications_notification(new_application.drive_id,new_application.company_id)
            return {"message": "Application submitted successfully"}, 201
        except Exception as e:
            db.session.rollback()
            return {"message": "Error occurred while saving the application"}, 500
    @jwt_required()    
    def put(self, app_id):
        data = request.form
        status = data.get('status')
        feedback=data.get('feedback')
        if not status:
            return {"message": "No status provided"}, 400
        application = Applications.query.get(app_id)
        if not application:
            return {"message": "Application not found"}, 404
        try:
            if status=='Selected' or status=='Rejected':
                interview_obj=Interview.query.filter_by(application_id=application.id,status='Scheduled').first()
                if interview_obj:
                    interview_obj.status='Completed'
            application.status = status
            application.feedback=feedback
            if 'ol' in request.files:
                file = request.files['ol']
                if file and file.filename != '':
                    ol_folder = current_app.config['OFFER_FOLDER']
                    os.makedirs(ol_folder, exist_ok=True)
                    filename = secure_filename(f"student_{application.id}_{file.filename}")
                    file_path = os.path.join(ol_folder, filename)
                    file.save(file_path)
                    application.ol_filename = filename
            db.session.commit()
            cache.delete(f'/applications/student/{application.student_id}')
            cache.delete(f'/applications/drive/{application.drive_id}')
            cache.delete(f'/applications/company/{application.drive.company_id}')
            cache.delete(f'/applications/{application.id}')
            cache.delete('/admin/applications')
            cache.delete('/interview/scheduled')
            cache.delete('/interview/completed')
            drives=Drives.query.filter_by(approval_status='approved',status_of_drive='active')
            for drive in drives:
                cache.delete(f"/applications/drive/{drive.id}")
            send_notification(status,app_id,feedback)
            return {"message": f"Successfully updated status to {status}"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "An error occurred while updating the application"}, 500
        
    @jwt_required()
    def delete(self):
        data = request.get_json()
        app_id = data.get('application_id') 
        if not app_id:
            return {"message": "Application ID is required"}, 400
        application = Applications.query.filter_by(id=app_id).first()
        if not application:
            return {"message": "No application found"}, 404
        try:
            db.session.delete(application)
            db.session.commit()
            cache.delete('/admin/applications')
            cache.delete('/counts')
            cache.delete(f'/applications/student/{application.student_id}')
            cache.delete(f'/applications/drive/{application.drive_id}')
            cache.delete(f'/applications/company/{application.company_id}')
            cache.delete('/admin/applications')
            cache.delete('/admin/drives')
            return {"message": "Application withdrawn successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": f"An error occurred: {str(e)}"}, 500
        
        
def applications_notification(drive_id,company_id):
    drive=Drives.query.filter_by(id=drive_id).first()
    message=f"New application received in the drive {drive.title} for the position {drive.position.title}"
    new_notificaton=Notification(message=message,company_id=company_id,drive_id=drive_id)
    db.session.add(new_notificaton)
    db.session.commit()

class ReminderAPI(Resource):
    @jwt_required()
    def get(self, student_id=None):
        result = []
        if student_id:
            reminders = Reminder.query.filter_by(student_id=student_id).all()
            for reminder in reminders:
                result.append({
                    "id": reminder.id,
                    "drive_id": reminder.drive_id,
                    "student_id": reminder.student_id,
                    "company_id": reminder.company_id
                })
        return {'reminders': result}, 200

    @jwt_required()
    def post(self):
        data=request.get_json()
        student_id = data.get('student_id')
        drive_id = data.get('drive_id')
        if not student_id or not drive_id:
            return {"message": "Missing student_id or drive_id"}, 400
        drive = Drives.query.get(drive_id)
        
        if not drive:
            return {"message": "Drive not found"}, 404
        existing_reminder = Reminder.query.filter_by(student_id=student_id, drive_id=drive_id).first()
        
        if existing_reminder:
            return {"message": "Reminder is already set"}, 400
        new_reminder = Reminder(
            student_id=student_id,
            drive_id=drive_id,
            company_id=drive.company_id
        )
        try:
            db.session.add(new_reminder)
            db.session.commit()
            return {"message": "Reminder set successfully"}, 201
            
        except Exception as e:
            db.session.rollback()
            print(f"Error setting reminder: {e}")
            return {"message": "An error occurred while saving the reminder"}, 500


        

class Interviews(Resource):
    @jwt_required()
    @cache.cached(timeout=300, key_prefix=get_url_cache_key)
    def get(self):
        result=[]
        scheduledInterviews=Interview.query.all()
        for interview in scheduledInterviews:
            result.append({
                'id':interview.id,
                'round_name':interview.round_name,
                'application_id':interview.application_id,
                'date':interview.date.isoformat(),
                'status':interview.status,
                'note':interview.note,
                'feedback':interview.feedback
            })
        return {'interviews': result}, 200
    
    @jwt_required()
    def post(self):
        if current_user.role != 'company':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
            
        data = request.get_json()
        
        application_id = data.get('application_id')
        round_name = data.get('round_name')
        date_str = data.get('date')
        meeting_link = data.get('meeting_link')
        note=data.get('note')
        if not all([application_id, round_name, date_str]):
            return make_response(jsonify({"message": "Application ID, Round Name, and Date are required"}), 400)
        try:
            application = Applications.query.filter_by(id=application_id).first()
            if not application:
                return make_response(jsonify({"message": "Student application not found"}), 404)
            scheduled_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
            new_interview = Interview(
                application_id=application_id,
                round_name=round_name,
                date=scheduled_date,
                meeting_link=meeting_link,
                status='Scheduled',
                note=note
            )
            db.session.add(new_interview)
            db.session.commit()
            cache.delete(f'/applications/student/{application.student_id}')
            cache.delete(f'/applications/{application.id}')
            cache.delete(f'/applications/company/{application.company_id}')
            cache.delete(f'/applications/drive/{application.drive_id}')
            drives=Drives.query.filter_by(approval_status='approved',status_of_drive='active')
            for drive in drives:
                cache.delete(f"/applications/drive/{drive.id}")
            cache.delete('/interview/scheduled')
            cache.delete('/interview/completed')
            send_interview_email.delay(application.student_id,application.drive_id,round_name, date_str, meeting_link,note)
            return make_response(jsonify({"message": "Interview scheduled successfully"}), 201)
        except ValueError:
            return make_response(jsonify({"message": "Invalid date format. Expected YYYY-MM-DDTHH:MM."}), 400)
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Failed to schedule interview", "error": str(e)}), 500)
    
    @jwt_required()
    def put(self):
        data = request.get_json()
        application_id = data.get('application_id')
        feedback=data.get('feedback')
        if not application_id:
            return make_response(jsonify({"message": "Application IDare required"}), 400)
        try:
            interview_obj=Interview.query.filter_by(application_id=application_id,status='Scheduled').first()
            if interview_obj:
                interview_obj.status='Completed'
                interview_obj.feedback=feedback
                db.session.commit()
                drives=Drives.query.filter_by(approval_status='approved',status_of_drive='active')
                for drive in drives:
                    cache.delete(f"/applications/drive/{drive.id}")
                cache.delete('/interview/scheduled')
                cache.delete('/interview/completed')
                return make_response(jsonify({"message": "Interview marked completed successfully"}), 200)
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Failed to mark interview as complete", "error": str(e)}), 500)

class Notifications(Resource):
    @jwt_required()
    def get(self, studentId=None, companyId=None):
        result = []
        try:
            if studentId:
                students_notifications = Notification.query.filter_by(student_id=studentId).all()
                for notification in students_notifications:
                    result.append({
                        "id": notification.id,
                        "reminder_id": notification.reminder_id,
                        "message": notification.message,
                        "is_read": notification.is_read,
                        "date_created": notification.date_created.isoformat() if notification.date_created else None,
                        "student_id": notification.student_id,
                        "drive_id": notification.drive_id,
                        "company_id": notification.company_id
                    })
                    
            if companyId:
                company_notifications = Notification.query.filter_by(company_id=companyId,student_id=None).all()
                for notification in company_notifications:
                    result.append({
                        "id": notification.id,
                        "reminder_id": notification.reminder_id,
                        "message": notification.message,
                        "is_read": notification.is_read,
                        "date_created": notification.date_created.isoformat() if notification.date_created else None,
                        "student_id": notification.student_id,
                        "drive_id": notification.drive_id,
                        "company_id": notification.company_id
                    })
                    
        except Exception as e:
            return make_response(jsonify({"message": "Failed to fetch notifications", "error": str(e)}), 500)
        return make_response(jsonify({"notifications": result}), 200)
    
    @jwt_required()
    def put(self):
        data=request.get_json()
        student_id=data.get('student_id')
        notification_id=data.get('id')
        company_id=data.get('company_id')
        try:
            if student_id:
                notification_obj=Notification.query.filter_by(student_id=student_id).all()
                for notification in notification_obj:
                    notification.is_read=True
                cache.delete(f"notifications/student/{current_user.id}")
            if company_id:
                notification_obj=Notification.query.filter_by(company_id=company_id,student_id=None).all()
                for notification in notification_obj:
                    notification.is_read=True
                cache.delete(f"notifications/company/{current_user.id}")
            if notification_id:
                notification_obj=Notification.query.filter_by(id=notification_id).first()
                notification_obj.is_read=True
                cache.delete(f"notifications/company/{current_user.id}")
                cache.delete(f"notifications/student/{current_user.id}")
            db.session.commit()
            return {"message": f"Successfully marked notification as read"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "An error occurred while updating the notification"}, 500
        
    @jwt_required()    
    def delete(self):
        data=request.get_json()
        notification_id=data.get('id')
        student_id=data.get('student_id')
        company_id=data.get('company_id')
        try:
            if notification_id:
                notification_obj=Notification.query.filter_by(id=notification_id).first()
                db.session.delete(notification_obj)
                cache.delete(f"notifications/company/{current_user.id}")
                cache.delete(f"notifications/student/{current_user.id}")
            elif student_id:
                notification_obj=Notification.query.filter_by(student_id=student_id).all()
                for notification in notification_obj:
                    db.session.delete(notification)
                cache.delete(f"notifications/student/{current_user.id}")
            elif company_id:
                notification_obj=Notification.query.filter_by(company_id=company_id,student_id=None).all()
                for notification in notification_obj:
                    db.session.delete(notification)
                cache.delete(f"notifications/company/{current_user.id}")
            db.session.commit()
            return {"message": f"Successfully deleted notifications"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "An error occurred while deleting the notification"}, 500
        
class CSVExportAPI(Resource):
    @jwt_required()
    def post(self, user_id=None,drive_id=None):
        if user_id:
            export_history_csv.delay(user_id)
        if drive_id:
            export_applications_csv.delay(drive_id)
        return {"message": "Export started. You will be notified when the CSV is ready."}, 202

class DownloadCSVAPI(Resource):
    @jwt_required()
    def get(self, filename):
        if '/' in filename or '\\' in filename:
            return {"message": "Invalid filename."}, 400
        directory = current_app.config['UPLOAD_FOLDER']
        
        try:
            return send_from_directory(directory, filename, as_attachment=True)
        except FileNotFoundError:
            return {"message": "File not found. It may have been deleted."}, 404

