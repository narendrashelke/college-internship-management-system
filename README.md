# College Internship Management System 🎓

A comprehensive, full-stack application designed to streamline the internship process for Students, Faculty members, and University Administrators. 

## 🌟 Key Features

### 👨‍🎓 For Students
* **Profile Management**: Build a professional profile, upload a custom avatar, and seamlessly drag-and-drop PDF resumes.
* **Internship Browsing**: Search, filter, and discover university-approved internships.
* **Application Tracking**: Monitor real-time status updates for applications (Pending, Shortlisted, Accepted, Rejected, Withdrawn).
* **Interview Scheduling**: View scheduled interview details, dates, and direct meeting links provided by Faculty.
* **5-Star Feedback System**: Rate and review completed internships across multiple metrics (Mentorship, Culture, Environment).

### 👨‍🏫 For Faculty
* **Internship Posting**: Create and publish rich internship opportunities tied to partnered companies.
* **Application Review Pipeline**: Review student applications, download resumes, and seamlessly update statuses (Accept/Reject).
* **Interview Management**: Schedule interviews with students, assign dates, and provide direct video-conferencing instructions.
* **Performance Analytics**: View dynamic dashboards showcasing active postings, total applications received, and success rates.

### 🛡️ For Administrators
* **Central Command Dashboard**: Oversee the entire ecosystem with top-level analytics (Total Users, Placement Rates, Average Stipends).
* **Company Management**: Add, approve, and manage corporate partners.
* **Quality Control**: Act as the final gatekeeper for Faculty-posted internships (Approve/Reject pending internships before they go live to students).
* **Comprehensive Reports**: Generate detailed system-wide compliance and performance metrics.

## 🛠️ Tech Stack
* **Backend**: FastAPI (Python)
* **Database**: SQLite3 (with threaded concurrency support)
* **Frontend**: Vanilla HTML5, CSS3, JavaScript (No heavy frameworks required)
* **Styling**: Custom CSS with FontAwesome integrations

## 🚀 Getting Started

### Prerequisites
* Python 3.9+
* `pip` package manager

### Installation

1. **Clone the repository**
2. **Install the dependencies**:
   ```bash
   pip install fastapi uvicorn python-multipart pydantic
   ```
3. **Run the Application**:
   ```bash
   python main.py
   ```
   *(The server will automatically start on `http://127.0.0.1:8000`)*

### Default Portals
* **Landing Page**: `http://127.0.0.1:8000/`
* **Student Portal**: `http://127.0.0.1:8000/my-applications`
* **Faculty Portal**: `http://127.0.0.1:8000/faculty-portal`
* **Admin Portal**: `http://127.0.0.1:8000/admin`

## 📂 Project Structure
* `main.py`: The core FastAPI backend application containing all routing, logic, and SQLite queries.
* `internship_system.db`: The master SQLite database containing all relational data.
* `static/`: Contains all frontend HTML interfaces, CSS, and JS.
* `static/resumes/`: Secure storage directory for student PDF resumes.
* `static/photos/`: Secure storage directory for user profile avatars.

## 🔒 Security & Data Integrity
* Enforces strict PDF-only parsing and 5MB size limits for all resume uploads.
* Employs real-time SQL injection protection via parameterized database queries.
* Protects against caching conflicts via dynamic timestamp injection on image updates.
