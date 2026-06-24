from models import *
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from celery import shared_task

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
        msg['Subject'] = f"Drive:{drive_info.title} is Active"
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