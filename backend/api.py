from unittest import result

from flask_restful import Resource
from flask import jsonify , make_response, request
from models import *
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, JWTManager, current_user
from datetime import datetime
import re
class Validation(Resource):
    def post(self):
        message = {
            "usernameError": "",
            "emailError": "",
            "contactError": "",
            "websiteError": ""
        }
        
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        contact = data.get('contact')
        website = data.get('website')
        
        if username:
            if User.query.filter_by(username=username).first():
                message["usernameError"] = "Username already exists"
            else:
                message["usernameError"] = "Username available"
                
        if email:
            if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$',email):
                message["emailError"] = "Please enter a valid email address"
            elif Students.query.filter_by(email=email).first():
                message["emailError"] = "Email already exists"
        if contact:
            if not re.match(r'^\d{10}$', contact):
                message["contactError"] = "Please enter a valid 10-digit contact number"
            elif Students.query.filter_by(contact=contact).first():
                message["contactError"] = "Contact number already exists"
            elif Companies.query.filter_by(contact=contact).first():
                message["contactError"] = "Contact number already exists"
        if website:
            if Companies.query.filter_by(website=website).first():
                message["websiteError"] = "Website already exists"
                
        return make_response(jsonify(message), 200)
    
class Student(Resource):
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
            "status": student.blacklisted
            }
            return make_response(jsonify({"student": student_data}), 200)

    
    def post(self):
        data=request.get_json()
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
        try:
            new_user = User(username=username, password_hash=password_hash, role='student')
            db.session.add(new_user)
            db.session.flush() 
            new_student = Students(id=new_user.id, fname=fname, lname=lname, dob=dob, contact=contact, email=email)
            db.session.add(new_student)
            db.session.commit()
            return make_response(jsonify({"message": "Student created successfully"}), 201)
        
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Registration failed", "error": str(e)}), 400)
        
class Company(Resource):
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
            "approval_status": company.approval_status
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
        try:
            new_user =User(username=username, password_hash=password_hash, role='company')
            db.session.add(new_user)
            db.session.flush() 
            new_company = Companies(id=new_user.id, name=name, contact=contact, website=website, hr_name=hr_name, industry=industry)
            db.session.add(new_company)
            db.session.commit()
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
        return make_response(jsonify(response_data), 200)
    
class Drive(Resource):
    @jwt_required()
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
                    "salary_range": drive_obj.salary_range
                }
            }, 200

        if status in ['upcoming', 'active']:
            drives_list = Drives.query.filter_by(status_of_drive=status,company_id=company_id).all()
            result = []
            for drive in drives_list:
                company_obj = Companies.query.filter_by(id=drive.company_id).first()
                company_name = company_obj.name if company_obj else "Unknown Company"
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

            if data.get('start_date'):
                drive_obj.start_date = datetime.strptime(data.get('start_date'), "%Y-%m-%d").date()
            if data.get('deadline'):
                drive_obj.deadline = datetime.strptime(data.get('deadline'), "%Y-%m-%d").date()

            db.session.commit()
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
            return{"message": "Drive deleted successfully"}, 200
        else:
            return{"message": "Drive not found"}, 404
    
    @jwt_required()
    def post(self):
        if current_user.role != 'company':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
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
                position_id = new_position.id
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to handle position structure", "error": str(e)}, 400
        try:
            new_drive = Drives(company_id=current_user.id,position_id=position_id ,title=title, description=description,experience=experience,salary_range=salary,skills=skills, eligibility_criteria=eligibility_criteria, start_date=drive_date,deadline=deadline_date)
            db.session.add(new_drive)
            db.session.commit()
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
        if action not in ['approve', 'reject']:
            return make_response(jsonify({"message": "Invalid action"}), 400)
        try:
            if company_id:
                company = Companies.query.filter_by(id=company_id).first()
                if not company:
                    return make_response(jsonify({"message": "Company not found"}), 404)
                company.approval_status = 'approved' if action == 'approve' else 'rejected'
                db.session.commit()
                return make_response(jsonify({"message": f"Company {action}d successfully"}), 200)
            elif drive_id:
                drive = Drives.query.filter_by(id=drive_id).first()
                if not drive:
                    return make_response(jsonify({"message": "Drive not found"}), 404)
                drive.approval_status = 'approved' if action == 'approve' else 'rejected'
                db.session.commit()
                return make_response(jsonify({"message": f"Drive {action}d successfully"}), 200)
            else:
                return make_response(jsonify({"message": "company_id or drive_id is required"}), 400)
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Action failed", "error": str(e)}), 400)
        

class Pending(Resource):
    @jwt_required()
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
            drives_list = Drives.query.filter_by(approval_status='pending').all()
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
            return{"message":"Drive is rejected by Admin , delete and try again"},400
        if drive.start_date > today:
            return {"message": "Drive cannot be Activate before its scheduled date"}, 400
        else:
            drive.status_of_drive="active"
            db.session.commit()
            return {"message": "Drive activated successfully"}, 200
        

class Position(Resource):
    @jwt_required()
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
        
        return {"message": f"Status successfully updated to {status}"}, 200
    
class AllList(Resource):
    @jwt_required()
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
            companies_list = Companies.query.all()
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
            drives_list = Drives.query.all()
            for drive in drives_list:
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
                    "job_title": drive.position.title if drive.position else "",
                    "job_description": drive.position.description if drive.position else "",
                    "salary_range": drive.salary_range,
                    "status_of_drive": drive.status_of_drive
                })
            return make_response(jsonify({"drives": result}), 200)
        elif obj=='applications':
            applications_list = Applications.query.all()
            for application in applications_list:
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
    def get(self):
        if current_user.role != 'admin':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        student_count = Students.query.count()
        company_count = Companies.query.count()
        drive_count = Drives.query.count()
        application_count = Applications.query.count()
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
        
        drives = Drives.query.filter(
            (Drives.title.ilike(f'%{query}%')) | 
            (Drives.description.ilike(f'%{query}%')) | 
            (Drives.skills.ilike(f'%{query}%'))
        ).all()
        student_usernames=[User.query.filter_by(id=s.id).first().username for s in students]
        company_usernames=[User.query.filter_by(id=c.id).first().username for c in companies]

        results = {
            "students": [{"username": username, "id": s.id, "fname": s.fname, "lname": s.lname, "email": s.email,"is_blacklisted": s.blacklisted,"contact":s.contact} for s in students for username in student_usernames if User.query.filter_by(id=s.id).first().username == username],
            "companies": [{"username": username, "id": c.id, "name": c.name, "website": c.website,"is_blacklisted": c.blacklisted,"contact":c.contact ,"industry": c.industry} for c in companies for username in company_usernames if User.query.filter_by(id=c.id).first().username == username],
            "drives": [{"id": d.id, "title": d.title, "description": d.description} for d in drives]
        }
        
        return make_response(jsonify(results), 200)
    
class StudentProfile(Resource):
    @jwt_required()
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
            "username": username
        }
        
        return make_response(jsonify(result), 200)
    
class CompanyProfile(Resource):
    @jwt_required()
    def get(self, company_id):
        company = Companies.query.filter_by(id=company_id).first()
        username=User.query.filter_by(id=company_id).first().username
        if not company:
            return make_response(jsonify({"message": "Company not found"}), 404)

        result = {
            "id": company.id,
            "name": company.name,
            "contact": company.contact,
            "website": company.website,
            "hr_name": company.hr_name,
            "industry": company.industry,
            "approval_status": company.approval_status,
            "blacklisted": company.blacklisted,
            "job_posting_status": company.job_posting_status,
            "username": username
        }
        
        return make_response(jsonify(result), 200)