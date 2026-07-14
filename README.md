# **Zentry Placement Portal**

## **About the Project**

Zentry Placement Portal is a web-based application designed to streamline the campus placement process. It allows companies to seamlessly post job drives and students to track and apply for opportunities. This helps the institute manage placements efficiently without the need to maintain cumbersome spreadsheets.

The application features a modular backend built with Flask and a responsive frontend built with Vue.js. It features dashboards for Admins, Companies, and Students, complete with automated reminders, email notifications, and interview scheduling capabilities.

## **Author**

* **Name:** Sairaj Dilip Darekar  
* **Roll No:** 24f2006230  
* **Email:** 24f2006230@ds.study.iitm.ac.in  
* **Program:** Bachelor of Science in Data Science and Applications

## **Tech Stack**

### **Backend**

* **Flask:** Core backend web framework  
* **SQLAlchemy & SQLite:** Object Relational Mapper and lightweight database for data storage  
* **Celery & Redis:** Handles background asynchronous tasks, email notifications, and automated reminders  
* **Flask-JWT-Extended:** JWT-based authentication and role-protected API access  
* **Flask-Caching:** Caches frequently accessed data to improve API response times  
* **Flask-CORS:** Enables secure cross-origin requests

### **Frontend**

* **Vue.js & Vue-Router:** Framework for Single Page Application (SPA) and client-side routing  
* **Pinia:** Global state management for tracking user sessions  
* **Bootstrap 5:** Frontend styling and responsive design  
* **Fetch API:** Handles HTTP requests to the Flask backend

## **Features**

* **Admin Dashboard:** Manage students and companies; view all drives and applications; approve/reject companies and drives.  
* **Company Dashboard:** Post active job drives, manage applications, update statuses, and schedule interviews.  
* **Student Dashboard:** Maintain profiles, apply to approved positions, track application statuses, and receive interview reminders.  
* **Automated Notifications:** Sends email notifications on status changes, drive approvals, and interview scheduling.  
* **CSV Exports:** Export reports for students and drives.

## **Getting Started: Installation & Execution Steps**

### **Prerequisites**

Make sure you have the following installed on your machine:

* Python 3.x  
* Node.js & npm  
* Docker (for running Redis and MailHog easily)

### **Step 1: Clone the Repository**

Clone the repository to your local machine and navigate to the project directory.

### **Step 2: Set up the Backend**

1. **Create and activate a virtual environment:**  
   \# Create virtual environment  
   python \-m venv env

   \# Activate it (Windows)  
   env\\Scripts\\activate

   \# Activate it (Mac/Linux)  
   source env/bin/activate

2. **Install Python dependencies:**  
   pip install \-r requirements.txt

### **Step 3: Start Services (Redis & MailHog)**

You need Redis for the Celery message broker and MailHog for testing email functionality. You can quickly run these using Docker:

1. **Run Redis (Port 6379):**  
   docker run \-d \-p 6379:6379 redis

2. **Run MailHog (Ports 1025 for SMTP, 8025 for Web UI):**  
   docker run \-d \-p 1025:1025 \-p 8025:8025 mailhog/mailhog

### **Step 4: Run Backend Servers**

You will need multiple terminal windows for this, ensuring your virtual environment is activated in each and you are in the backend directory.

1. **Run the Flask App (Terminal 1):**  
   cd backend  
   python app.py

2. **Run the Celery Worker (Terminal 2):**  
   cd backend  
   celery \-A celery\_worker worker \-l info \--pool=solo

3. **Run the Celery Beat (Terminal 3):**  
   cd backend  
   celery \-A celery\_worker beat \-l info

### **Step 5: Set up and Run the Frontend**

Open a new terminal window (no virtual environment needed).

1. **Navigate to the frontend directory:**  
   cd frontend

2. **Install Node modules:**  
   npm install

3. **Run the Vue Development Server:**  
   npm run dev

The frontend application should now be running locally on http://localhost:5173.