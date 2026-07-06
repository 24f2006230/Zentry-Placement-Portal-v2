from models import *
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from celery import shared_task
from datetime import datetime,timedelta

@shared_task
def send_status_update_email(student_email, student_name, company_name, job_title, new_status, feedback):
    sender_email = "no-reply@zentry.com"
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = student_email
    msg['Subject'] = f"Application Update: {job_title} at {company_name}"
    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <h3>Hello {student_name},</h3>
        <p>There has been an update to your application for the <strong>{job_title}</strong> position at <strong>{company_name}</strong>.</p>
        <p>Your current status is now: <span style="padding: 4px 8px; background-color: #e2e8f0; border-radius: 4px;"><strong>{new_status}</strong></span></p>
        <br>
        <h4>Feedback from the Reviewer:</h4>
        <blockquote style="border-left: 4px solid #0d6efd; padding-left: 10px; color: #555; background-color: #f8f9fa; padding: 10px;">
            {feedback if feedback else "No specific feedback was provided for this update."}
        </blockquote>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
      </body>
    </html>
    """
    
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
        return f"Email successfully sent to {student_email}"
    except Exception as e:
        return f"Failed to send email: {str(e)}"
    
@shared_task
def remind_students(student_ids,drive_id):
    sender_email = "no-reply@zentry.com"
    drive_info=Drives.query.filter_by(id=drive_id).first()
    for student_id in student_ids:
        student_info=Students.query.filter_by(id=student_id).first()
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = student_info.email
        msg['Subject'] = f"Drive : {drive_info.title} is Active"
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
        <h3>Hello {student_info.fname} {student_info.lname} ,</h3>
        <p>The Drive {drive_info.title} for the position of <strong>{drive_info.position.title}</strong> at the company <strong>{drive_info.company.name}</strong> is now Active.</p>
        <p>You can now <strong>Apply</strong> to this Drive</p>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
        </body>
        </html>
        """
        msg.attach(MIMEText(html_body, 'html'))
        try:
            with smtplib.SMTP('127.0.0.1', 1025) as server:
                server.send_message(msg)
        except Exception as e:
            print(f"Failed to send email to {student_info.email}: {str(e)}")

@shared_task
def notify_company_for_drive(drive_id,status,feedback):
    if status=='approve':
        status='Approved'
    elif status=='reject':
        status='Rejected'
    sender_email = "no-reply@zentry.com"
    drive_info=Drives.query.filter_by(id=drive_id).first()
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = drive_info.company.email
    msg['Subject'] = f"Drive : {drive_info.title} is {status} by the Admin"
    html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
        <h3>Hello {drive_info.company.name} ,</h3>
        <p>The Drive {drive_info.title} for the position of <strong>{drive_info.position.title}</strong> was {status} by the Zentry Admin.
        <br>
        <h4>Feedback from the Admin:</h4>
        <blockquote style="border-left: 4px solid #0d6efd; padding-left: 10px; color: #555; background-color: #f8f9fa; padding: 10px;">
            {feedback if feedback else "No specific feedback was provided for this update."}
        </blockquote>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
        </body>
        </html>
        """
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
    except Exception as e:
            print(f"Failed to send email to {drive_info.company.email}: {str(e)}")

@shared_task
def notify_company(company_id,status,feedback):
    if status=='approve':
        status='Approved'
    elif status=='reject':
        status='Rejected'
    sender_email = "no-reply@zentry.com"
    company=Companies.query.filter_by(id=company_id).first()
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = company.email
    msg['Subject'] = f"Approval Status : Your account on Zentry was {status}"
    html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
        <h3>Hello {company.name} ,</h3>
        <p>Your account on Zentry Placement Portal is {status} by the Admin
        <br>
        <h4>Feedback from the Admin:</h4>
        <blockquote style="border-left: 4px solid #0d6efd; padding-left: 10px; color: #555; background-color: #f8f9fa; padding: 10px;">
            {feedback if feedback else "No specific feedback was provided for this update."}
        </blockquote>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
        </body>
        </html>
        """
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
    except Exception as e:
            print(f"Failed to send email to {company.email}: {str(e)}")
            
@shared_task
def send_interview_email(student_id,drive_id, round_name, date_str, meeting_link,note):
    student=Students.query.filter_by(id=student_id).first()
    drive=Drives.query.filter_by(id=drive_id).first()
    dt_object = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
    formatted_date = dt_object.strftime('%B %d, %Y at %I:%M %p')
    sender_email = "no-reply@zentry.com"
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = student.email
    msg['Subject'] = f"Interview  : Your interview is scheduled"
    html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
        <h3>Hello {student.fname} {student.lname} ,</h3>
        <br>
        <h4>Your application in the drive {drive.title} for the position {drive.position.title} is shortlisted and your interview is scheduled at:</h4>
        <strong>Round Name</strong> : {round_name}
        <br>
        <strong>Date</strong> : {formatted_date}
        <br>
        <strong>Meeting Link</strong> : {meeting_link if meeting_link else "Not Provided"}
        <br>
        <strong>Note</strong> : {note if note else "No note was provided."}
        <br>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
        </body>
        </html>
        """
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
    except Exception as e:
            print(f"Failed to send email to {student.email}: {str(e)}")

@shared_task
def send_interview_reminder_email():
    tomorrow = datetime.utcnow() + timedelta(days=1)
    interviews = Interview.query.filter(Interview.date <= tomorrow, Interview.status == 'Scheduled').all()
    sender_email = "no-reply@zentry.com"
    for interview in interviews:
        date_str = interview.date.strftime('%B %d, %Y at %I:%M %p')
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = interview.application.student.email
        msg['Subject'] = f"Interview Scheduled: {interview.round_name} for {interview.application.drive.position.title}"
    
        html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <h3>Hello {interview.application.student.fname},</h3>
        <p>You have an interview scheduled for the <strong>{interview.application.drive.position.title}</strong> position at <strong>{interview.application.company.name}</strong>.</p>
        
        <div style="background-color: #f8f9fa; border-left: 4px solid #0d6efd; padding: 15px; margin: 15px 0;">
          <p style="margin: 0 0 8px 0;"><strong>Round:</strong> {interview.round_name}</p>
          <p style="margin: 0 0 8px 0;"><strong>Date & Time:</strong> {date_str}</p>
          <p style="margin: 0;"><strong>Meeting Link:</strong> <a href="{interview.meeting_link}" style="color: #0d6efd; text-decoration: none;">{interview.meeting_link if interview.meeting_link else 'To be provided'}</a></p>
        </div>
        <br>
        <p>Please make sure to log in 5 minutes before your scheduled time slot. Good luck!</p>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
      </body>
    </html>
    """
    
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
        return f"Interview reminder email successfully sent to {interview.application.student.email}"
    except Exception as e:
        return f"Failed to send email: {str(e)}"