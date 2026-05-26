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
            if user.query.filter_by(username=username).first():
                message["usernameError"] = "Username already exists"
            else:
                message["usernameError"] = "Username available"
                
        if email:
            if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$',email):
                message["emailError"] = "Please enter a valid email address"
            elif students.query.filter_by(email=email).first():
                message["emailError"] = "Email already exists"
        if contact:
            if not re.match(r'^\d{10}$', contact):
                message["contactError"] = "Please enter a valid 10-digit contact number"
            elif students.query.filter_by(contact=contact).first():
                message["contactError"] = "Contact number already exists"
            elif companies.query.filter_by(contact=contact).first():
                message["contactError"] = "Contact number already exists"
        if website:
            if companies.query.filter_by(website=website).first():
                message["websiteError"] = "Website already exists"
                
        return make_response(jsonify(message), 200)
    
class Student(Resource):
    def get(self,username):
        student=user.query.filter_by(username=username,role='student').first()
        if not student:
            return make_response(jsonify({"message": "Student not found"}), 404)
        return make_response(jsonify({"student": student.username}), 200)
    
    def post(self):
        data=request.get_json()
        username=data.get('username')
        if user.query.filter_by(username=username).first():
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
        if students.query.filter_by(contact=contact).first():
            return make_response(jsonify({"message": "Contact number already exists"}), 400)
        email=data.get('email')
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$',email):
            return make_response(jsonify({"message": "Please enter a valid email address"}), 400)
        if students.query.filter_by(email=email).first():
            return make_response(jsonify({"message": "Email already exists"}), 400)
        try:
            new_user = user(username=username, password_hash=password_hash, role='student')
            db.session.add(new_user)
            db.session.flush() 
            new_student = students(id=new_user.id, fname=fname, lname=lname, dob=dob, contact=contact, email=email)
            db.session.add(new_student)
            db.session.commit()
            return make_response(jsonify({"message": "Student created successfully"}), 201)
        
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Registration failed", "error": str(e)}), 400)
class Company(Resource):
    @jwt_required()
    def get(self):
        if current_user.role != 'company':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        company = companies.query.filter_by(id=current_user.id).first()
        user_obj = user.query.filter_by(id=current_user.id).first()
        if not company:
            return make_response(jsonify({"message": "Company not found"}), 404)
        company_data = {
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
        if user.query.filter_by(username=username).first():
            return make_response(jsonify({"message": "Username already exists"}), 400)
        name=data.get('name')
        password_hash=generate_password_hash(data.get('password'))
        contact=data.get('contact')
        industry=data.get('industry')
        if not re.match(r'^\d{10}$', contact):
            return make_response(jsonify({"message": "Please enter a valid 10-digit contact number"}), 400)
        if companies.query.filter_by(contact=contact).first():
            return make_response(jsonify({"message": "Contact number already exists"}), 400)
        website=data.get('website')
        if companies.query.filter_by(website=website).first():
            return make_response(jsonify({"message": "Website already exists"}), 400)
        hr_name=data.get('hr_name')
        try:
            new_user = user(username=username, password_hash=password_hash, role='company')
            db.session.add(new_user)
            db.session.flush() 
            new_company = companies(id=new_user.id, name=name, contact=contact, website=website, hr_name=hr_name, industry=industry)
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

        user_obj=user.query.filter_by(username=username).first()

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
            company_obj = companies.query.filter_by(id=user_obj.id).first()
            if company_obj and company_obj.approval_status == 'pending':
                response_data["approval_status"] = 'pending'
            elif company_obj and company_obj.approval_status == 'rejected':
                response_data["approval_status"] = 'rejected'
            elif company_obj and company_obj.approval_status == 'approved':
                response_data["approval_status"] = 'approved'
        return make_response(jsonify(response_data), 200)
    
class Drive(Resource):
    @jwt_required()
    def get(self, status):  # Ensure this parameter matches the '<string:status>' route exactly
        if status == 'upcoming':
            drives_list = drives.query.filter_by(status_of_drive='upcoming').all()
        elif status == 'active':
            drives_list = drives.query.filter_by(status_of_drive='active').all()
        else:
            return make_response(jsonify({"message": "Invalid status type"}), 400)
            
        result = []
        for drive in drives_list:
            company_obj = companies.query.filter_by(id=drive.company_id).first()
            company_name = company_obj.name if company_obj else "Unknown Company"
            
            result.append({
                "drive_id": drive.id,
                "drive_title": drive.title,
                "company_name": company_name,
                "drive_date": drive.start_date.strftime("%Y-%m-%d"),
                "drive_deadline": drive.deadline.strftime("%Y-%m-%d"),
                "position_title": drive.position.title,
                "salary_range":drive.salary_range,
                "eligibility_criteria": drive.eligibility_criteria,
                "status_of_drive": drive.status_of_drive,
            })
        return make_response(jsonify({"drives": result}), 200)
    
    @jwt_required()
    def post(self):
        if current_user.role != 'company':
            return make_response(jsonify({"message": "Unauthorized"}), 403)
        data = request.get_json()
        title = data.get('title')
        description = data.get('description')
        eligibility_criteria = data.get('eligibility_criteria')
        drive_date_string = data.get('drive_date')
        try:
            drive_date = datetime.strptime(drive_date_string, "%Y-%m-%d").date()
        except ValueError:
            return make_response(jsonify({"message": "Invalid date format. Expected YYYY-MM-DD"}), 400)
        
        try:
            new_drive = drives(company_id=current_user.id, title=title, description=description, eligibility_criteria=eligibility_criteria, drive_date=drive_date)
            db.session.add(new_drive)
            db.session.commit()
            return make_response(jsonify({"message": "Drive created successfully"}), 201)
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"message": "Failed to create drive", "error": str(e)}), 400)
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
                company = companies.query.filter_by(id=company_id).first()
                if not company:
                    return make_response(jsonify({"message": "Company not found"}), 404)
                company.approval_status = 'approved' if action == 'approve' else 'rejected'
                db.session.commit()
                return make_response(jsonify({"message": f"Company {action}d successfully"}), 200)
            elif drive_id:
                drive = drives.query.filter_by(id=drive_id).first()
                if not drive:
                    return make_response(jsonify({"message": "Drive not found"}), 404)
                drive.status_of_drive = 'approved' if action == 'approve' else 'rejected'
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
            companies_list = companies.query.filter_by(approval_status='pending').all()
            for company in companies_list:
                user_obj = user.query.filter_by(id=company.id).first()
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
            drives_list = drives.query.filter_by(approval_status='pending').all()
            for drive in drives_list:
                company_obj = companies.query.filter_by(id=drive.company_id).first()
                company_name = company_obj.name if company_obj else "Unknown Company"
                result.append({
                    "drive_id": drive.id,
                        "drive_title": drive.title,
                        "company_name": company_name,
                        "drive_date": drive.drive_date.strftime("%Y-%m-%d")
                    })
            return make_response(jsonify({"drives": result}), 200)
        else:
            return make_response(jsonify({"message": "Invalid object type"}), 400)
