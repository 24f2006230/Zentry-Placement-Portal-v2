from email.mime.base import MIMEBase
from fileinput import filename
from models import *
import os
from config import BASE_DIR, db,Config
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email import encoders
import os
import time
from celery import current_app, shared_task
from datetime import datetime,timedelta
import csv
from extensions import cache

@shared_task
def send_status_update_email(student_email, student_name, company_name, job_title, new_status, feedback,ol_filename=None):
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
            {feedback if feedback!=None else "No specific feedback was provided for this update."}
        </blockquote>
        <br>
        <p>Best regards,<br>The Zentry Team</p>
      </body>
    </html>
    """
    
    msg.attach(MIMEText(html_body, 'html'))
    if ol_filename:
        filepath = os.path.join(Config.OFFER_FOLDER, ol_filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, "rb") as attachment:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(attachment.read())
                
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={ol_filename}",
                )
                msg.attach(part)
            except Exception as attach_err:
                print(f"Failed to attach offer letter: {str(attach_err)}")
        else:
            print(f"Offer letter file not found at: {filepath}")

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
            {feedback if feedback!=None else "No specific feedback was provided for this update."}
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
    new_notification = Notification(
        message=f"Your interview for the drive {drive.title} is scheduled on {formatted_date}.\nCheck your email for details.",student_id=student.id,drive_id=drive.id,
        company_id=drive.company.id,)
    db.session.add(new_notification)
    db.session.commit()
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
    
@shared_task
def export_history_csv(user_id):
    filename = f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
    filepath = os.path.join(BASE_DIR, 'static', 'uploads', filename)
    
    with open(filepath, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Student ID', 'Company', 'Drive Title', 'Status', 'Date Applied'])
        apps = Applications.query.filter_by(student_id=user_id).all()
        for app in apps:
            writer.writerow([app.student.id, app.company.name, app.drive.title, app.status, app.date])
    notification = Notification(
        message=f"Your CSV export is ready to download. File: {filename}",
        is_read=False
    )
    notification.student_id = user_id
    db.session.add(notification)
    db.session.commit()
    user=Students.query.filter_by(id=user_id).first()
    sender_email = "no-reply@zentry.com"
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = user.email
    msg['Subject'] = f"Report  : Your Application History CSV is Ready"
    html_body = f"""
    <html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h3>Hello {user.fname} {user.lname},</h3>
    <p>Your requested Application History CSV report is attached to this email.</p>
    <br>
    <p>Best regards,<br><strong>The Zentry Team</strong></p>
  </body>
</html>
"""
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with open(filepath, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
            "Content-Disposition",
            f"attachment; filename= {filename}",
        )
            msg.attach(part)
    except FileNotFoundError:
        print(f"Could not find file {filepath} to attach.")
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
    except Exception as e:
            print(f"Failed to send email to {user.email}: {str(e)}")
    return filepath


@shared_task
def export_applications_csv(drive_id):
    filename = f"{drive_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
    filepath = os.path.join(BASE_DIR, 'static', 'uploads', filename)
    
    with open(filepath, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Student Name','Contact','Email','Skills','Education','Experience', 'Status', 'Date Applied','Interview Status'])
        apps = Applications.query.filter_by(drive_id=drive_id).all()
        for app in apps:
            interview = Interview.query.filter_by(application_id=app.id,status='Scheduled').first()
            if not interview:
                interview=Interview.query.filter_by(application_id=app.id,status='Completed').first()
            writer.writerow([app.student.fname + " " + app.student.lname, app.student.contact, app.student.email,app.student.skills, app.student.education,app.student.experience, app.status, app.date, interview.status if interview else 'Not Scheduled'])
    notification = Notification(
        message=f"Your CSV export is ready to download. File: {filename}",
        is_read=False
    )
    notification.company_id = Drives.query.filter_by(id=drive_id).first().company.id
    db.session.add(notification)
    db.session.commit()
    drive=Drives.query.filter_by(id=drive_id).first()
    sender_email = "no-reply@zentry.com"
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = drive.company.email
    msg['Subject'] = f"Report  : Your Application History CSV is Ready"
    html_body = f"""
    <html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h3>Hello {drive.company.name},</h3>
    <p>Your requested Application History CSV report for the drive {Drives.query.filter_by(id=drive_id).first().title} is attached to this email.</p>
    <br>
    <p>Best regards,<br><strong>The Zentry Team</strong></p>
  </body>
</html>
"""
    msg.attach(MIMEText(html_body, 'html'))
    try:
        with open(filepath, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
            "Content-Disposition",
            f"attachment; filename= {filename}",
        )
            msg.attach(part)
    except FileNotFoundError:
        print(f"Could not find file {filepath} to attach.")
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
    except Exception as e:
            print(f"Failed to send email to {drive.company.email}: {str(e)}")
    return filepath

@shared_task(ignore_result=True)
def send_monthly_admin_report():
    today = datetime.now() 
    first_day_this_month = today.replace(day=1)
    last_day_prev_month = first_day_this_month - timedelta(days=1)
    first_day_prev_month = last_day_prev_month.replace(day=1)

    drives_count = Drives.query.filter(Drives.start_date >= first_day_prev_month.date(),Drives.start_date <= last_day_prev_month.date(),Drives.status == 'active').count()
    applications_count = Applications.query.filter(Applications.date >= first_day_prev_month.date(),Applications.date <= last_day_prev_month.date()).count()
    selected_count = Applications.query.filter(Applications.date >= first_day_prev_month.date(),Applications.date <= last_day_prev_month.date(),Applications.status == 'Selected').count()

    admin = User.query.filter_by(role='admin').first()

    if not admin:
        print("No admin found in the database.")
        return "No admin found."
    month_name = first_day_prev_month.strftime("%B %Y")
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <h3>Monthly Placement Activity Report - {month_name}</h3>
            <p>Hello Admin,</p>
            <p>Here is the placement activity summary for Zentry over the last month:</p>
            <table style="border-collapse: collapse; width: 50%; margin-top: 15px; margin-bottom: 15px;">
                <tr>
                    <td style="border: 1px solid #ddd; padding: 8px;"><strong>Drives Conducted</strong></td>
                    <td style="border: 1px solid #ddd; padding: 8px; text-align: center;">{drives_count}</td>
                </tr>
                <tr>
                    <td style="border: 1px solid #ddd; padding: 8px;"><strong>Students Applied (Total Applications)</strong></td>
                    <td style="border: 1px solid #ddd; padding: 8px; text-align: center;">{applications_count}</td>
                </tr>
                <tr>
                    <td style="border: 1px solid #ddd; padding: 8px;"><strong>Students Selected</strong></td>
                    <td style="border: 1px solid #ddd; padding: 8px; text-align: center;">{selected_count}</td>
                </tr>
            </table>
            <p>Best regards,<br><strong>The Zentry Team</strong></p>
        </body>
    </html>
    """
    msg = MIMEMultipart()
    msg['From'] = 'no-reply@zentry.com'
    msg['To'] = 'admin@zentry.com'
    msg['Subject'] = f"Zentry Monthly Report : {month_name} Activity"
    
    msg.attach(MIMEText(html_body, 'html'))
    
    try:
        with smtplib.SMTP('127.0.0.1', 1025) as server:
            server.send_message(msg)
        return "Monthly report sent successfully."
    except Exception as e:
        error_msg = f"Failed to send monthly report to {'admin@zentry.com'}: {str(e)}"
        print(error_msg)
        return error_msg
    
@shared_task(ignore_result=True)
def clean_old_csv_files(days_old=7):
    folder_path = Config.UPLOAD_FOLDER
    current_time = time.time()
    cutoff_time = current_time - (days_old * 86400)
    deleted_count = 0
    
    if not os.path.exists(folder_path):
        return "Upload folder does not exist."
    for filename in os.listdir(folder_path):
        if filename.endswith('.csv'):
            file_path = os.path.join(folder_path, filename)
            if os.path.isfile(file_path):
                file_mod_time = os.path.getmtime(file_path)
                if file_mod_time < cutoff_time:
                    try:
                        os.remove(file_path)
                        deleted_count += 1
                    except Exception as e:
                        print(f"Error deleting {file_path}: {str(e)}")
                        
    return f"Cleanup complete: Deleted {deleted_count} old CSV files."

@shared_task(ignore_result=True)
def closeDrives():
    current_date=datetime.today().date()
    drives=Drives.query.filter(Drives.status_of_drive != 'closed').all()
    for drive in drives:
        if drive.deadline<=current_date:
            drive.status_of_drive='closed'
            cache.delete('/admin/drives')
            cache.delete(f'/drives/active/{drive.company_id}')
            cache.delete(f'/drives/upcoming/{drive.company_id}')
            cache.delete(f'/drives/closed/{drive.company_id}')
            cache.delete(f'/drive/{drive.id}')
    db.session.commit()
    
        
