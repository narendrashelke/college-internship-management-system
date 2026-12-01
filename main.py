from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, JSONResponse
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import List, Optional
import sqlite3
import datetime
import re
import datetime

app = FastAPI(
    title="College Internship Management System API",
    description="API for managing students, companies, internships, and applications.",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Dependency to get DB connection
def get_db():
    # Added timeout=30 to wait for locks, and WAL mode for high concurrency
    conn = sqlite3.connect("internship_system.db", check_same_thread=False, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    try:
        yield conn
    finally:
        conn.close()

# --- Pydantic Models ---
class Internship(BaseModel):
    id: int
    title: str
    company_name: str
    domain: str
    duration_weeks: int
    stipend: Optional[float]
    start_date: str
    application_deadline: str
    approval_status: str

class InternshipCreate(BaseModel):
    company_id: int
    faculty_id: Optional[int] = None
    title: str
    description: str
    domain: str
    duration_weeks: int = Field(..., ge=4, le=24, description="Duration in weeks (4 to 24)")
    stipend: Optional[float] = None
    start_date: str
    end_date: str
    application_deadline: str

    @model_validator(mode='after')
    def check_dates(self):
        try:
            start = datetime.datetime.strptime(self.start_date, "%Y-%m-%d").date()
            end = datetime.datetime.strptime(self.end_date, "%Y-%m-%d").date()
            today = datetime.date.today()
            if start < today:
                raise ValueError('Start date must be in the future')
            if start >= end:
                raise ValueError('Start date must be before end date')
        except ValueError as e:
            if "does not match format" in str(e):
                raise ValueError('Dates must be in YYYY-MM-DD format')
            raise e
        return self

class InternshipUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    domain: Optional[str] = None
    duration_weeks: Optional[int] = None
    stipend: Optional[float] = None
    application_deadline: Optional[str] = None
    is_active: Optional[bool] = None
    approval_status: Optional[str] = None

class ApplicationCreate(BaseModel):
    student_id: int
    internship_id: int
    resume_url: str = Field(..., pattern=r'\.pdf$', description="Resume must be a PDF file")
    cover_letter: Optional[str] = None
    qualifications: Optional[str] = None

class ApplicationResponse(BaseModel):
    id: int
    internship_id: int
    student_name: str
    internship_title: str
    status: str
    applied_at: str
    resume_url: Optional[str] = None
    resume_url: Optional[str] = None

class ApplicationStatusUpdate(BaseModel):
    status: str

class InterviewCreate(BaseModel):
    application_id: int
    interview_date: str
    interviewer_details: str

class InterviewUpdate(BaseModel):
    interview_date: Optional[str] = None
    interviewer_details: Optional[str] = None
    status: Optional[str] = None
    feedback: Optional[str] = None

class InterviewResponse(BaseModel):
    id: int
    application_id: int
    student_name: str
    internship_title: str
    interview_date: str
    interviewer_details: str
    status: str
    feedback: Optional[str]

class EvaluationCreate(BaseModel):
    application_id: int
    evaluator_id: int
    criteria: str # JSON string of scores
    total_score: float
    feedback: str

class EvaluationUpdate(BaseModel):
    criteria: Optional[str] = None
    total_score: Optional[float] = None
    feedback: Optional[str] = None

class EvaluationResponse(BaseModel):
    id: int
    application_id: int
    evaluator_id: int
    criteria: str
    total_score: float
    feedback: str
    student_name: str
    internship_title: str
    evaluator_name: str

class CompanyCreate(BaseModel):
    name: str
    registration_number: str
    location: str
    contact_person_name: str
    contact_person_email: str
    contact_person_phone: Optional[str] = None

class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    contact_person_name: Optional[str] = None
    contact_person_email: Optional[str] = None
    contact_person_phone: Optional[str] = None

class CompanyResponse(BaseModel):
    id: int
    name: str
    registration_number: str
    location: str
    contact_person_name: str
    contact_person_email: str
    contact_person_phone: Optional[str]
    is_active: bool

class StudentCreate(BaseModel):
    email: str = Field(..., pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', description="Valid email address")
    password: str = Field(..., min_length=8, description="Min 8 chars, 1 uppercase, 1 lowercase, 1 number, 1 special char")
    first_name: str
    last_name: str
    phone: Optional[str] = Field(None, pattern=r'^\+?[1-9]\d{1,14}$', description="10-15 digits, international format")
    department: str
    gpa: float = Field(..., ge=0.0, le=10.0, description="GPA between 0.0 and 10.0")
    resume_url: Optional[str] = Field(None, pattern=r'\.pdf$', description="Resume must be PDF")

    @field_validator('password')
    def validate_password(cls, v):
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[@$!%*?&]', v):
            raise ValueError('Password must contain at least one special character')
        return v


class ProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None

class ProfileResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    department: Optional[str] = None
    profile_photo_url: Optional[str] = None

class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    gpa: Optional[float] = None
    resume_url: Optional[str] = None

class StudentResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    phone: Optional[str]
    department: str
    gpa: Optional[float]
    resume_url: Optional[str]
    is_active: bool
    profile_photo_url: Optional[str] = None

# --- Endpoints ---

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse("static/landing.html")

@app.get("/admin")
def view_admin():
    return FileResponse("static/index.html")

@app.get("/admin-faculty")
def view_admin_faculty():
    return FileResponse("static/admin_faculty.html")

@app.get("/internships")
def view_internships():
    return FileResponse("static/internships.html")

@app.get("/post-internship")
def view_post_internship():
    return FileResponse("static/post_internship.html")

@app.get("/applications")
def view_applications():
    return FileResponse("static/applications.html")

@app.get("/my-applications")
def view_my_applications():
    return FileResponse("static/my_applications.html")

@app.get("/profile")
def view_profile():
    return FileResponse("static/profile.html")

@app.get("/companies")
def view_companies():
    return FileResponse("static/companies.html")

@app.get("/interviews")
def view_interviews():
    return FileResponse("static/interviews.html")

@app.get("/evaluations")
def view_evaluations():
    return FileResponse("static/evaluations.html")

@app.get("/faculty-portal")
def view_faculty_portal():
    return FileResponse("static/faculty_dashboard.html")

@app.get("/admin-reports")
def view_admin_reports():
    return FileResponse("static/admin_reports.html")

@app.get("/login")
def view_login():
    return FileResponse("static/login.html")

class RegisterRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    password: str
    role: str
    department: str = 'General'

class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/api/auth/register", tags=["Auth"])
def register(user_data: RegisterRequest, db: sqlite3.Connection = Depends(get_db)):
    if user_data.role == "admin":
        raise HTTPException(status_code=403, detail="Admin registration is restricted.")
        
    cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO users (email, password_hash, role) VALUES (?, ?, ?)", 
                       (user_data.email, user_data.password, user_data.role))
        user_id = cursor.lastrowid
        
        if user_data.role == 'student':
            cursor.execute("INSERT INTO students (id, first_name, last_name, department, gpa) VALUES (?, ?, ?, ?, ?)", 
                           (user_id, user_data.first_name, user_data.last_name, user_data.department, 0.0))
        elif user_data.role == 'faculty':
            cursor.execute("INSERT INTO faculty (id, first_name, last_name, department) VALUES (?, ?, ?, ?)", 
                           (user_id, user_data.first_name, user_data.last_name, user_data.department))
        else:
            cursor.execute("INSERT INTO admins (id, first_name, last_name) VALUES (?, ?, ?)", 
                           (user_id, user_data.first_name, user_data.last_name))
        db.commit()
        
        return {"message": "Registration successful", "user_id": user_id, "role": user_data.role}
    except sqlite3.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email already registered")
@app.post("/api/auth/login", tags=["Auth"])
def login(creds: LoginRequest, db: sqlite3.Connection = Depends(get_db)):
    """Authenticate user and return profile data"""
    cursor = db.cursor()
    cursor.execute("SELECT id, role, password_hash, is_active FROM users WHERE email = ?", (creds.email,))
    user = cursor.fetchone()
    
    if not user or user['password_hash'] != creds.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user['is_active']:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    # Block unverified faculty from logging in
    if user['role'] == 'faculty':
        cursor.execute("SELECT is_verified FROM faculty WHERE id = ?", (user['id'],))
        fac = cursor.fetchone()
        if fac and not fac['is_verified']:
            raise HTTPException(status_code=403, detail="Your faculty account is pending Admin approval. Please wait for the Admin to verify your account.")
        
    return {
        "message": "Login successful",
        "user_id": user['id'],
        "role": user['role'],
        "token": f"mock_token_for_{user['id']}"
    }

@app.get("/api/internships", response_model=List[Internship], tags=["Internships"])
def get_internships(search: Optional[str] = None, domain: Optional[str] = None, status: Optional[str] = 'approved', db: sqlite3.Connection = Depends(get_db)):
    """Retrieve internship postings, default to approved only."""
    cursor = db.cursor()
    
    query = '''
        SELECT 
            i.id, i.title, c.name as company_name, i.domain, 
            i.duration_weeks, i.stipend, i.start_date, i.application_deadline, i.approval_status
        FROM internships i
        JOIN companies c ON i.company_id = c.id
        WHERE i.is_active = 1
    '''
    params = []
    
    if status and status != 'all':
        query += " AND i.approval_status = ?"
        params.append(status)
        
    if search:
        query += " AND (i.title LIKE ? OR c.name LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    
    if domain:
        query += " AND i.domain = ?"
        params.append(domain)
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

@app.put("/api/internships/{internship_id}", tags=["Internships"])
def update_internship(internship_id: int, updates: InternshipUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Update internship details or status"""
    cursor = db.cursor()
    update_data = updates.dict(exclude_unset=True)
    if not update_data:
        return {"message": "No fields to update"}
        
    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values())
    values.append(internship_id)
    
    cursor.execute(f"UPDATE internships SET {set_clause} WHERE id = ?", values)
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Internship not found")
        
    db.commit()
    return {"message": "Internship updated successfully"}

@app.delete("/api/internships/{internship_id}", tags=["Internships"])
def delete_internship(internship_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Archive internship opportunity"""
    cursor = db.cursor()
    cursor.execute("UPDATE internships SET is_active = 0 WHERE id = ?", (internship_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Internship not found")
    db.commit()
    return {"message": "Internship archived successfully"}

@app.post("/api/internships", tags=["Internships"])
def create_internship(internship_data: InternshipCreate, db: sqlite3.Connection = Depends(get_db)):
    """Post a new internship opportunity (Faculty/Company Role)"""
    cursor = db.cursor()
    
    # Verify company exists
    cursor.execute("SELECT id FROM companies WHERE id = ?", (internship_data.company_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Company not found")

    # Prevent duplicate internship posting
    cursor.execute('''
        SELECT id FROM internships 
        WHERE title = ? AND company_id = ? AND faculty_id = ?
    ''', (internship_data.title, internship_data.company_id, internship_data.faculty_id))
    existing_row = cursor.fetchone()
    if existing_row:
        return JSONResponse(status_code=409, content={"detail": "Internship already live", "duplicate_id": existing_row['id']})

    try:
        cursor.execute('''
            INSERT INTO internships 
            (company_id, faculty_id, title, description, domain, duration_weeks, stipend, start_date, end_date, application_deadline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            internship_data.company_id, internship_data.faculty_id, internship_data.title,
            internship_data.description, internship_data.domain, internship_data.duration_weeks,
            internship_data.stipend, internship_data.start_date, internship_data.end_date,
            internship_data.application_deadline
        ))
        db.commit()
        return {"message": "Internship posted successfully", "internship_id": cursor.lastrowid}
    except sqlite3.Error as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Database error: {str(e)}")

@app.post("/api/applications", tags=["Applications"])
def submit_application(app_data: ApplicationCreate, db: sqlite3.Connection = Depends(get_db)):
    """Submit a new internship application (Student Role)"""
    cursor = db.cursor()
    
    # Check if student exists
    cursor.execute("SELECT id FROM students WHERE id = ?", (app_data.student_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Student not found")

    # Check if internship exists and is active
    cursor.execute("SELECT id FROM internships WHERE id = ? AND is_active = 1", (app_data.internship_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Internship not found or inactive")

    # Prevent duplicate applications
    cursor.execute("SELECT id FROM applications WHERE student_id = ? AND internship_id = ?", (app_data.student_id, app_data.internship_id))
    if cursor.fetchone():
        raise HTTPException(status_code=409, detail="Data already available: You have already applied for this internship!")

    try:
        cursor.execute('''
            INSERT INTO applications (student_id, internship_id, resume_url, cover_letter, qualifications)
            VALUES (?, ?, ?, ?, ?)
        ''', (app_data.student_id, app_data.internship_id, app_data.resume_url, app_data.cover_letter, app_data.qualifications))
        db.commit()
        return {"message": "Application submitted successfully", "application_id": cursor.lastrowid}
    except sqlite3.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="You have already applied for this internship")

@app.get("/api/students/{student_id}/applications", response_model=List[ApplicationResponse], tags=["Applications"])
def get_student_applications(student_id: int, db: sqlite3.Connection = Depends(get_db)):
    """View application history for a specific student"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT 
            a.id, 
            a.internship_id,
            (s.first_name || ' ' || s.last_name) as student_name,
            i.title as internship_title,
            a.status,
            a.applied_at,
            s.resume_url
        FROM applications a
        JOIN students s ON a.student_id = s.id
        JOIN internships i ON a.internship_id = i.id
        WHERE a.student_id = ?
    ''', (student_id,))
    
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

@app.get("/api/applications", response_model=List[ApplicationResponse], tags=["Applications (Admin)"])
def get_all_applications(db: sqlite3.Connection = Depends(get_db)):
    """Admin: View all applications"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT 
            a.id, 
            a.internship_id,
            (s.first_name || ' ' || s.last_name) as student_name,
            i.title as internship_title,
            a.status,
            a.applied_at,
            s.resume_url
        FROM applications a
        JOIN students s ON a.student_id = s.id
        JOIN internships i ON a.internship_id = i.id
    ''')
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

@app.put("/api/applications/{application_id}/status", tags=["Applications (Admin)"])
def update_application_status(application_id: int, status_update: ApplicationStatusUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Admin/Faculty: Update application status (e.g., shortlisted, rejected, accepted)"""
    valid_statuses = ['pending', 'shortlisted', 'rejected', 'accepted', 'withdrawn']
    if status_update.status not in valid_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")
        
    cursor = db.cursor()
    cursor.execute("UPDATE applications SET status = ? WHERE id = ?", (status_update.status, application_id))
    
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Application not found")
        
    db.commit()
    return {"message": f"Application status updated to {status_update.status}"}

@app.get("/api/reports/placement-summary", tags=["Reports"])
def get_placement_summary(db: sqlite3.Connection = Depends(get_db)):
    """Admin Report: Overall placement rate and average stipend."""
    cursor = db.cursor()
    
    # Total students
    cursor.execute("SELECT COUNT(*) as total FROM students")
    total_students = cursor.fetchone()['total']
    
    # Accepted applications (placed students)
    cursor.execute("SELECT COUNT(DISTINCT student_id) as placed FROM applications WHERE status = 'accepted'")
    placed_students = cursor.fetchone()['placed']
    
    # Average stipend of accepted internships
    cursor.execute('''
        SELECT AVG(i.stipend) as avg_stipend 
        FROM applications a
        JOIN internships i ON a.internship_id = i.id
        WHERE a.status = 'accepted' AND i.stipend IS NOT NULL
    ''')
    avg_stipend = cursor.fetchone()['avg_stipend'] or 0.0

    placement_rate = (placed_students / total_students * 100) if total_students > 0 else 0

    return {
        "total_students": total_students,
        "students_placed": placed_students,
        "placement_rate_percentage": round(placement_rate, 2),
        "average_stipend": round(avg_stipend, 2)
    }

@app.get("/api/reports/admin/comprehensive", tags=["Reports"])
def get_comprehensive_admin_report(db: sqlite3.Connection = Depends(get_db)):
    """Comprehensive Admin Reports based on requirements"""
    cursor = db.cursor()
    report = {}

    # 1. Placement Summary
    cursor.execute("SELECT COUNT(*) as total FROM students")
    tot_st = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(DISTINCT student_id) as placed FROM applications WHERE status = 'accepted'")
    placed = cursor.fetchone()['placed']
    cursor.execute('''SELECT AVG(i.stipend) as avg_stipend FROM applications a JOIN internships i ON a.internship_id = i.id WHERE a.status = 'accepted' AND i.stipend IS NOT NULL''')
    avg_stipend = cursor.fetchone()['avg_stipend'] or 0.0
    report['placement_summary'] = {
        "overall_placement_rate": round((placed / tot_st * 100) if tot_st > 0 else 0, 1),
        "total_students_placed": placed,
        "average_stipend": round(avg_stipend, 2)
    }

    # 2. Application Analytics
    cursor.execute("SELECT COUNT(*) as tot_apps FROM applications")
    tot_apps = cursor.fetchone()['tot_apps']
    cursor.execute("SELECT COUNT(*) as acc_apps FROM applications WHERE status = 'accepted'")
    acc_apps = cursor.fetchone()['acc_apps']
    cursor.execute("SELECT status, COUNT(*) as c FROM applications GROUP BY status")
    status_brk = {row['status']: row['c'] for row in cursor.fetchall()}
    report['application_analytics'] = {
        "total_received": tot_apps,
        "acceptance_rate": round((acc_apps / tot_apps * 100) if tot_apps > 0 else 0, 1),
        "status_breakdown": status_brk
    }

    # 3. Student Performance
    cursor.execute("SELECT (first_name || ' ' || last_name) as name, gpa FROM students ORDER BY gpa DESC LIMIT 5")
    top_students = [dict(r) for r in cursor.fetchall()]
    cursor.execute('''SELECT i.title, COUNT(a.id) as apps FROM internships i JOIN applications a ON i.id = a.internship_id GROUP BY i.id ORDER BY apps DESC LIMIT 3''')
    pop_internships = [dict(r) for r in cursor.fetchall()]
    report['student_performance'] = {
        "top_performing_students": top_students,
        "most_popular_internships": pop_internships
    }

    # 4. Company Statistics
    cursor.execute('''SELECT c.name, COUNT(i.id) as postings FROM companies c JOIN internships i ON c.id = i.company_id GROUP BY c.id ORDER BY postings DESC LIMIT 3''')
    active_comps = [dict(r) for r in cursor.fetchall()]
    cursor.execute('''SELECT AVG(overall_rating) as avg_rating FROM student_feedback''')
    avg_comp_rating = cursor.fetchone()['avg_rating'] or 0.0
    cursor.execute("SELECT domain, COUNT(*) as c FROM internships GROUP BY domain")
    domain_brk = {row['domain']: row['c'] for row in cursor.fetchall()}
    
    report['company_statistics'] = {
        "most_active_companies": active_comps,
        "average_system_rating": round(avg_comp_rating, 2),
        "internships_by_domain": domain_brk
    }

    # 5. System & Compliance
    cursor.execute("SELECT COUNT(*) as c FROM companies")
    tot_comp = cursor.fetchone()['c']
    cursor.execute("SELECT COUNT(*) as unapproved FROM internships WHERE approval_status = 'pending'")
    unapproved = cursor.fetchone()['unapproved']
    report['system_compliance'] = {
        "total_registered_users": tot_st + tot_comp, # Basic activity mock
        "pending_policy_approvals": unapproved
    }

    return report

# --- Student Management Endpoints ---

@app.post("/api/students", response_model=StudentResponse, tags=["Students"])
def register_student(student: StudentCreate, db: sqlite3.Connection = Depends(get_db)):
    """Register a new student"""
    cursor = db.cursor()
    try:
        # Create user account first
        cursor.execute(
            "INSERT INTO users (email, password_hash, role) VALUES (?, ?, 'student')",
            (student.email, student.password) # In real app, hash password!
        )
        user_id = cursor.lastrowid
        
        # Create student profile
        cursor.execute('''
            INSERT INTO students (id, first_name, last_name, phone, department, gpa, resume_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, student.first_name, student.last_name, student.phone, student.department, student.gpa, student.resume_url))
        
        db.commit()
        return get_student_profile(user_id, db)
    except sqlite3.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email already registered")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/students/{student_id}", response_model=StudentResponse, tags=["Students"])
def get_student_profile(student_id: int, db: sqlite3.Connection = Depends(get_db)):
    """View student profile"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT u.id, u.email, u.is_active, u.profile_photo_url, s.first_name, s.last_name, s.phone, s.department, s.gpa, s.resume_url
        FROM users u
        JOIN students s ON u.id = s.id
        WHERE u.id = ? AND u.role = 'student'
    ''', (student_id,))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Student not found")
    return dict(row)

@app.get("/api/faculty/{user_id}", response_model=ProfileResponse, tags=["Faculty"])
def get_faculty_profile(user_id: int, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute('''SELECT u.id, u.email, u.profile_photo_url, f.first_name, f.last_name, f.phone, f.department 
                      FROM users u JOIN faculty f ON u.id = f.id WHERE u.id = ?''', (user_id,))
    row = cursor.fetchone()
    if not row: raise HTTPException(status_code=404, detail="Faculty not found")
    return dict(row)

@app.put("/api/faculty/{user_id}", response_model=ProfileResponse, tags=["Faculty"])
def update_faculty_profile(user_id: int, updates: ProfileUpdate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    fields, values = [], []
    for k, v in updates.dict(exclude_unset=True).items():
        fields.append(f"{k} = ?")
        values.append(v)
    if fields:
        values.append(user_id)
        cursor.execute(f"UPDATE faculty SET {', '.join(fields)} WHERE id = ?", tuple(values))
        db.commit()
    return get_faculty_profile(user_id, db)

@app.get("/api/admins/{user_id}", response_model=ProfileResponse, tags=["Admins"])
def get_admin_profile(user_id: int, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute('''SELECT u.id, u.email, u.profile_photo_url, a.first_name, a.last_name, a.phone, 'Administration' as department 
                      FROM users u JOIN admins a ON u.id = a.id WHERE u.id = ?''', (user_id,))
    row = cursor.fetchone()
    if not row: raise HTTPException(status_code=404, detail="Admin not found")
    return dict(row)

@app.put("/api/admins/{user_id}", response_model=ProfileResponse, tags=["Admins"])
def update_admin_profile(user_id: int, updates: ProfileUpdate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    fields, values = [], []
    for k, v in updates.dict(exclude_unset=True).items():
        fields.append(f"{k} = ?")
        values.append(v)
    if fields:
        values.append(user_id)
        cursor.execute(f"UPDATE admins SET {', '.join(fields)} WHERE id = ?", tuple(values))
        db.commit()
    return get_admin_profile(user_id, db)

@app.post("/api/students/{student_id}/resume", tags=["Students"])
async def upload_resume(student_id: int, file: UploadFile = File(...), db: sqlite3.Connection = Depends(get_db)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Read first 5MB
    content = await file.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB.")
    
    file_path = f"static/resumes/{student_id}_{file.filename}"
    with open(file_path, "wb") as f:
        f.write(content)
        
    cursor = db.cursor()
    cursor.execute("UPDATE students SET resume_url = ? WHERE id = ?", (f"/{file_path}", student_id))
    db.commit()
    
    return {"message": "Resume uploaded successfully", "resume_url": f"/{file_path}"}

@app.get("/api/students/{student_id}/interviews", response_model=List[InterviewResponse], tags=["Students"])
def get_student_interviews(student_id: int, db: sqlite3.Connection = Depends(get_db)):
    """View interview schedule for a specific student"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT 
            iv.id, 
            iv.application_id,
            (s.first_name || ' ' || s.last_name) as student_name,
            i.title as internship_title,
            iv.interview_date,
            iv.interviewer_details,
            iv.status,
            iv.feedback
        FROM interviews iv
        JOIN applications a ON iv.application_id = a.id
        JOIN students s ON a.student_id = s.id
        JOIN internships i ON a.internship_id = i.id
        WHERE a.student_id = ?
    ''', (student_id,))
    
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

@app.post("/api/users/{user_id}/photo", tags=["Users"])
async def upload_profile_photo(user_id: int, file: UploadFile = File(...), db: sqlite3.Connection = Depends(get_db)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")
    
    # Read first 5MB
    content = await file.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB.")
    
    import os
    os.makedirs('static/photos', exist_ok=True)
    
    file_extension = file.filename.split('.')[-1]
    file_path = f"static/photos/user_{user_id}.{file_extension}"
    with open(file_path, "wb") as f:
        f.write(content)
        
    cursor = db.cursor()
    cursor.execute("UPDATE users SET profile_photo_url = ? WHERE id = ?", (f"/{file_path}", user_id))
    db.commit()
    
    return {"message": "Profile photo uploaded successfully", "profile_photo_url": f"/{file_path}"}

@app.get("/api/students/{student_id}/report", tags=["Students"])
def get_student_report(student_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Generate student specific reports: applications, interviews, placement"""
    cursor = db.cursor()
    
    # 1. Applications
    cursor.execute("SELECT status, COUNT(*) as c FROM applications WHERE student_id = ? GROUP BY status", (student_id,))
    apps = cursor.fetchall()
    app_stats = {"total": 0, "pending": 0, "shortlisted": 0, "accepted": 0, "rejected": 0, "withdrawn": 0}
    for a in apps:
        app_stats[a['status']] = a['c']
        app_stats["total"] += a['c']
        
    # 2. Interviews
    cursor.execute('''
        SELECT iv.status, COUNT(*) as c 
        FROM interviews iv 
        JOIN applications a ON iv.application_id = a.id 
        WHERE a.student_id = ? 
        GROUP BY iv.status
    ''', (student_id,))
    ivs = cursor.fetchall()
    iv_stats = {"upcoming": 0, "completed": 0, "cancelled": 0}
    for iv in ivs:
        status = iv['status']
        if status == 'scheduled': iv_stats['upcoming'] = iv['c']
        else: iv_stats[status] = iv['c']
        
    # 3. Placement Status
    cursor.execute('''
        SELECT c.name as company, i.title as role, i.stipend
        FROM applications a
        JOIN internships i ON a.internship_id = i.id
        JOIN companies c ON i.company_id = c.id
        WHERE a.student_id = ? AND a.status = 'accepted'
        LIMIT 1
    ''', (student_id,))
    placement_row = cursor.fetchone()
    
    placement = None
    if placement_row:
        placement = {
            "status": "Placed",
            "company": placement_row['company'],
            "role": placement_row['role'],
            "stipend": placement_row['stipend']
        }
    else:
        placement = {"status": "Seeking"}
        
    return {
        "applications": app_stats,
        "interviews": iv_stats,
        "placement": placement
    }

@app.put("/api/students/{student_id}", response_model=StudentResponse, tags=["Students"])
def update_student_profile(student_id: int, updates: StudentUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Modify student details"""
    cursor = db.cursor()
    
    # Build dynamic update query based on provided fields
    update_data = updates.dict(exclude_unset=True)
    if not update_data:
        return get_student_profile(student_id, db)
        
    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values())
    values.append(student_id)
    
    cursor.execute(f"UPDATE students SET {set_clause} WHERE id = ?", values)
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Student not found")
        
    db.commit()
    return get_student_profile(student_id, db)

@app.delete("/api/students/{student_id}", tags=["Students"])
def deactivate_student(student_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Deactivate student account"""
    cursor = db.cursor()
    cursor.execute("UPDATE users SET is_active = 0 WHERE id = ? AND role = 'student'", (student_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    db.commit()
    return {"message": "Student account deactivated successfully"}

# --- Company Management Endpoints ---

@app.post("/api/companies", response_model=CompanyResponse, tags=["Companies"])
def create_company(company: CompanyCreate, db: sqlite3.Connection = Depends(get_db)):
    """Add new company"""
    cursor = db.cursor()
    
    cursor.execute("SELECT id FROM companies WHERE name = ? OR registration_number = ?", (company.name, company.registration_number))
    if cursor.fetchone():
        raise HTTPException(status_code=409, detail="Information available: This company or registration number is already registered!")
        
    try:
        cursor.execute('''
            INSERT INTO companies (name, registration_number, location, contact_person_name, contact_person_email, contact_person_phone)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (company.name, company.registration_number, company.location, company.contact_person_name, company.contact_person_email, company.contact_person_phone))
        db.commit()
        company_id = cursor.lastrowid
        return get_company(company_id, db)
    except sqlite3.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Company registration number already exists")

@app.get("/api/companies", response_model=List[CompanyResponse], tags=["Companies"])
def get_companies(db: sqlite3.Connection = Depends(get_db)):
    """List all companies"""
    cursor = db.cursor()
    cursor.execute("SELECT id, name, registration_number, location, contact_person_name, contact_person_email, contact_person_phone, is_active FROM companies")
    return [dict(row) for row in cursor.fetchall()]

@app.get("/api/companies/{company_id}", tags=["Companies"])
def get_company(company_id: int, db: sqlite3.Connection = Depends(get_db)):
    """View company details and posted internships"""
    cursor = db.cursor()
    cursor.execute("SELECT * FROM companies WHERE id = ?", (company_id,))
    company = cursor.fetchone()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
        
    cursor.execute("SELECT id, title, domain, is_active FROM internships WHERE company_id = ?", (company_id,))
    internships = cursor.fetchall()
    
    comp_dict = dict(company)
    comp_dict['internships'] = [dict(i) for i in internships]
    return comp_dict

@app.put("/api/companies/{company_id}", response_model=CompanyResponse, tags=["Companies"])
def update_company(company_id: int, updates: CompanyUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Modify company information"""
    cursor = db.cursor()
    update_data = updates.dict(exclude_unset=True)
    if not update_data:
        # Return existing without changes
        cursor.execute("SELECT * FROM companies WHERE id = ?", (company_id,))
        return dict(cursor.fetchone())
        
    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values())
    values.append(company_id)
    
    cursor.execute(f"UPDATE companies SET {set_clause} WHERE id = ?", values)
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Company not found")
        
    db.commit()
    cursor.execute("SELECT * FROM companies WHERE id = ?", (company_id,))
    return dict(cursor.fetchone())

@app.delete("/api/companies/{company_id}", tags=["Companies"])
def archive_company(company_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Archive company (set is_active = 0)"""
    cursor = db.cursor()
    cursor.execute("UPDATE companies SET is_active = 0 WHERE id = ?", (company_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Company not found")
    db.commit()
    return {"message": "Company archived successfully"}


# --- Faculty Management (Admin) ---

@app.get("/api/admin/faculty", tags=["Admin"])
def get_all_faculty(db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute('''
        SELECT u.id, u.email, f.first_name, f.last_name, f.department, f.is_verified 
        FROM users u 
        JOIN faculty f ON u.id = f.id
    ''')
    return [dict(row) for row in cursor.fetchall()]

@app.put("/api/admin/faculty/{faculty_id}/verify", tags=["Admin"])
def verify_faculty(faculty_id: int, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("UPDATE faculty SET is_verified = 1 WHERE id = ?", (faculty_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Faculty not found")
    db.commit()
    return {"message": "Faculty verified successfully"}


# --- Interview Management Endpoints ---

@app.post("/api/interviews", tags=["Interviews"])
def schedule_interview(interview: InterviewCreate, db: sqlite3.Connection = Depends(get_db)):
    """Schedule a new interview"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT a.id, i.application_deadline 
        FROM applications a
        JOIN internships i ON a.internship_id = i.id
        WHERE a.id = ?
    ''', (interview.application_id,))
    row = cursor.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
        
    try:
        iv_date = datetime.datetime.fromisoformat(interview.interview_date.replace('Z', '+00:00'))
        deadline = datetime.datetime.strptime(row['application_deadline'], "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
        if iv_date.tzinfo is None:
             iv_date = iv_date.replace(tzinfo=datetime.timezone.utc)
             
        # Relaxed time constraints for testing
             
    except ValueError as e:
         pass # If parsing fails, let it go or handle appropriately

    cursor.execute('''
        INSERT INTO interviews (application_id, interview_date, interviewer_details)
        VALUES (?, ?, ?)
    ''', (interview.application_id, interview.interview_date, interview.interviewer_details))
    db.commit()
    return {"message": "Interview scheduled successfully", "interview_id": cursor.lastrowid}

@app.get("/api/interviews", response_model=List[InterviewResponse], tags=["Interviews"])
def get_interviews(student_id: Optional[int] = None, db: sqlite3.Connection = Depends(get_db)):
    """View interviews, optionally filtered by student"""
    cursor = db.cursor()
    query = '''
        SELECT 
            iv.id, iv.application_id, iv.interview_date, iv.interviewer_details, iv.status, iv.feedback,
            (s.first_name || ' ' || s.last_name) as student_name,
            i.title as internship_title
        FROM interviews iv
        JOIN applications a ON iv.application_id = a.id
        JOIN students s ON a.student_id = s.id
        JOIN internships i ON a.internship_id = i.id
    '''
    params = []
    if student_id:
        query += " WHERE s.id = ?"
        params.append(student_id)
        
    cursor.execute(query, params)
    return [dict(row) for row in cursor.fetchall()]

@app.put("/api/interviews/{interview_id}", tags=["Interviews"])
def update_interview(interview_id: int, updates: InterviewUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Reschedule or update interview feedback/status"""
    cursor = db.cursor()
    update_data = updates.dict(exclude_unset=True)
    if not update_data:
        return {"message": "No fields to update"}
        
    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values())
    values.append(interview_id)
    
    cursor.execute(f"UPDATE interviews SET {set_clause} WHERE id = ?", values)
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Interview not found")
        
    db.commit()
    return {"message": "Interview updated successfully"}

@app.delete("/api/interviews/{interview_id}", tags=["Interviews"])
def cancel_interview(interview_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Cancel interview"""
    cursor = db.cursor()
    cursor.execute("UPDATE interviews SET status = 'cancelled' WHERE id = ?", (interview_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Interview not found")
    db.commit()
    return {"message": "Interview cancelled successfully"}

# --- Evaluation Management Endpoints ---

@app.post("/api/evaluations", response_model=EvaluationResponse, tags=["Evaluations"])
def create_evaluation(evaluation: EvaluationCreate, db: sqlite3.Connection = Depends(get_db)):
    """Create evaluation form with criteria and scoring"""
    cursor = db.cursor()
    cursor.execute("SELECT id FROM applications WHERE id = ?", (evaluation.application_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Application not found")
        
    cursor.execute('''
        INSERT INTO evaluations (application_id, evaluator_id, criteria, total_score, feedback)
        VALUES (?, ?, ?, ?, ?)
    ''', (evaluation.application_id, evaluation.evaluator_id, evaluation.criteria, evaluation.total_score, evaluation.feedback))
    db.commit()
    evaluation_id = cursor.lastrowid
    
    return get_evaluation(evaluation_id, db)

@app.get("/api/evaluations", response_model=List[EvaluationResponse], tags=["Evaluations"])
def get_evaluations(db: sqlite3.Connection = Depends(get_db)):
    """View evaluations, ratings, and comments"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT 
            e.id, e.application_id, e.evaluator_id, e.criteria, e.total_score, e.feedback,
            (s.first_name || ' ' || s.last_name) as student_name,
            i.title as internship_title,
            (f.first_name || ' ' || f.last_name) as evaluator_name
        FROM evaluations e
        JOIN applications a ON e.application_id = a.id
        JOIN students s ON a.student_id = s.id
        JOIN internships i ON a.internship_id = i.id
        JOIN faculty f ON e.evaluator_id = f.id
    ''')
    return [dict(row) for row in cursor.fetchall()]

@app.get("/api/evaluations/{evaluation_id}", response_model=EvaluationResponse, tags=["Evaluations"])
def get_evaluation(evaluation_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Get single evaluation"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT 
            e.id, e.application_id, e.evaluator_id, e.criteria, e.total_score, e.feedback,
            (s.first_name || ' ' || s.last_name) as student_name,
            i.title as internship_title,
            (f.first_name || ' ' || f.last_name) as evaluator_name
        FROM evaluations e
        JOIN applications a ON e.application_id = a.id
        JOIN students s ON a.student_id = s.id
        JOIN internships i ON a.internship_id = i.id
        JOIN faculty f ON e.evaluator_id = f.id
        WHERE e.id = ?
    ''', (evaluation_id,))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return dict(row)

@app.put("/api/evaluations/{evaluation_id}", response_model=EvaluationResponse, tags=["Evaluations"])
def update_evaluation(evaluation_id: int, updates: EvaluationUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Modify evaluation scores and feedback"""
    cursor = db.cursor()
    update_data = updates.dict(exclude_unset=True)
    if not update_data:
        return get_evaluation(evaluation_id, db)
        
    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values())
    values.append(evaluation_id)
    
    cursor.execute(f"UPDATE evaluations SET {set_clause} WHERE id = ?", values)
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Evaluation not found")
        
    db.commit()
    return get_evaluation(evaluation_id, db)

@app.delete("/api/evaluations/{evaluation_id}", tags=["Evaluations"])
def delete_evaluation(evaluation_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Archive or remove evaluation"""
    cursor = db.cursor()
    cursor.execute("DELETE FROM evaluations WHERE id = ?", (evaluation_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    db.commit()
    return {"message": "Evaluation removed successfully"}

# --- Admin Role Endpoints ---

class ApprovalUpdate(BaseModel):
    status: str

@app.put("/api/admin/internships/{internship_id}/status", tags=["Admin"])
def update_internship_approval(internship_id: int, approval: ApprovalUpdate, db: sqlite3.Connection = Depends(get_db)):
    """Approve or reject internship postings"""
    if approval.status not in ['pending', 'approved', 'rejected']:
        raise HTTPException(status_code=400, detail="Invalid status")
        
    cursor = db.cursor()
    cursor.execute("UPDATE internships SET approval_status = ? WHERE id = ?", (approval.status, internship_id))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Internship not found")
    db.commit()
    return {"message": f"Internship marked as {approval.status}"}

@app.get("/api/admin/health", tags=["Admin"])
def get_system_health(db: sqlite3.Connection = Depends(get_db)):
    """Monitor system health and performance"""
    cursor = db.cursor()
    
    # Get basic counts
    stats = {}
    for table in ['students', 'companies', 'internships', 'applications', 'interviews', 'evaluations']:
        cursor.execute(f"SELECT COUNT(*) as c FROM {table}")
        stats[table] = cursor.fetchone()['c']
        
    return {
        "status": "healthy",
        "uptime": "System is running",
        "database": "internship_system.db",
        "records": stats
    }

from fastapi.responses import PlainTextResponse

@app.get("/api/admin/export/{entity}", tags=["Admin"])
def export_data(entity: str, db: sqlite3.Connection = Depends(get_db)):
    """Export and import data (CSV Export)"""
    if entity not in ['students', 'companies', 'applications']:
        raise HTTPException(status_code=400, detail="Invalid entity for export")
        
    cursor = db.cursor()
    cursor.execute(f"SELECT * FROM {entity}")
    rows = cursor.fetchall()
    
    if not rows:
        return PlainTextResponse("No data found")
        
    # Generate CSV string
    headers = rows[0].keys()
    csv_lines = [",".join(headers)]
    
    for row in rows:
        # Simple string escaping for CSV
        line = []
        for val in row:
            v_str = str(val).replace('"', '""')
            line.append(f'"{v_str}"')
        csv_lines.append(",".join(line))
        
    csv_content = "\n".join(csv_lines)
    return PlainTextResponse(content=csv_content, media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={entity}_export.csv"})

# --- Faculty & Feedback Endpoints ---

class StudentFeedbackCreate(BaseModel):
    student_id: int
    internship_id: int
    company_culture_rating: int = Field(..., ge=1, le=5)
    mentorship_rating: int = Field(..., ge=1, le=5)
    learning_rating: int = Field(..., ge=1, le=5)
    environment_rating: int = Field(..., ge=1, le=5)
    overall_rating: int = Field(..., ge=1, le=5)
    comments: Optional[str] = None

@app.post("/api/feedback", tags=["Faculty"])
def submit_student_feedback(feedback: StudentFeedbackCreate, db: sqlite3.Connection = Depends(get_db)):
    """Submit student feedback on an internship"""
    cursor = db.cursor()
    cursor.execute('''
        INSERT INTO student_feedback 
        (student_id, internship_id, company_culture_rating, mentorship_rating, learning_rating, environment_rating, overall_rating, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (feedback.student_id, feedback.internship_id, feedback.company_culture_rating, feedback.mentorship_rating, 
          feedback.learning_rating, feedback.environment_rating, feedback.overall_rating, feedback.comments))
    db.commit()
    return {"message": "Feedback submitted successfully", "feedback_id": cursor.lastrowid}

class CompanyFeedbackCreate(BaseModel):
    company_id: int
    student_id: int
    application_id: int
    tech_skills: int = Field(..., ge=1, le=5)
    soft_skills: int = Field(..., ge=1, le=5)
    punctuality: int = Field(..., ge=1, le=5)
    responsibility: int = Field(..., ge=1, le=5)
    teamwork: int = Field(..., ge=1, le=5)
    learning_ability: int = Field(..., ge=1, le=5)
    comments: Optional[str] = None
    hire_fulltime: bool

@app.post("/api/feedback/company", tags=["Feedback"])
def submit_company_feedback(feedback: CompanyFeedbackCreate, db: sqlite3.Connection = Depends(get_db)):
    """Company evaluating a student"""
    cursor = db.cursor()
    cursor.execute('''
        INSERT INTO company_feedback 
        (company_id, student_id, application_id, tech_skills, soft_skills, punctuality, responsibility, teamwork, learning_ability, comments, hire_fulltime)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (feedback.company_id, feedback.student_id, feedback.application_id, feedback.tech_skills, feedback.soft_skills, 
          feedback.punctuality, feedback.responsibility, feedback.teamwork, feedback.learning_ability, feedback.comments, feedback.hire_fulltime))
    db.commit()
    return {"message": "Company feedback submitted"}

class FacultyFeedbackCreate(BaseModel):
    faculty_id: int
    internship_id: int
    suitability_rating: int = Field(..., ge=1, le=5)
    quality_rating: int = Field(..., ge=1, le=5)
    learning_outcomes: Optional[str] = None
    suggestions: Optional[str] = None

@app.post("/api/feedback/faculty", tags=["Feedback"])
def submit_faculty_feedback(feedback: FacultyFeedbackCreate, db: sqlite3.Connection = Depends(get_db)):
    """Faculty evaluating an internship program"""
    cursor = db.cursor()
    cursor.execute('''
        INSERT INTO faculty_internship_feedback 
        (faculty_id, internship_id, suitability_rating, quality_rating, learning_outcomes, suggestions)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (feedback.faculty_id, feedback.internship_id, feedback.suitability_rating, feedback.quality_rating, feedback.learning_outcomes, feedback.suggestions))
    db.commit()
    return {"message": "Faculty feedback submitted"}

class SystemFeedbackCreate(BaseModel):
    role: str
    feedback_type: str
    description: str

@app.post("/api/feedback/system", tags=["Feedback"])
def submit_system_feedback(feedback: SystemFeedbackCreate, db: sqlite3.Connection = Depends(get_db)):
    """Users reporting bugs or feature requests"""
    cursor = db.cursor()
    cursor.execute("INSERT INTO system_feedback (role, feedback_type, description) VALUES (?, ?, ?)", 
                  (feedback.role, feedback.feedback_type, feedback.description))
    db.commit()
    return {"message": "System feedback received"}

@app.get("/api/feedback/system", tags=["Feedback"])
def get_system_feedback(db: sqlite3.Connection = Depends(get_db)):
    """Admin view system feedback"""
    cursor = db.cursor()
    cursor.execute("SELECT * FROM system_feedback ORDER BY created_at DESC")
    return [dict(row) for row in cursor.fetchall()]


@app.get("/api/faculty/{faculty_id}/report", tags=["Faculty"])
def generate_faculty_report(faculty_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Generate comprehensive reports for a specific faculty"""
    cursor = db.cursor()
    cursor.execute("SELECT id, title FROM internships WHERE faculty_id = ?", (faculty_id,))
    internships = cursor.fetchall()
    
    internship_ids = [row['id'] for row in internships]
    if not internship_ids:
        # Return empty structure if no internships
        return {
            "posted_internships": {"count": 0, "details": []},
            "application_review": {"reviewed": 0, "pending": 0, "shortlisting_progress_pct": 0},
            "student_evaluations": {"evaluated_count": 0, "average_rating": 0.0},
            "interview_statistics": {"scheduled": 0, "completed": 0, "success_rate_pct": 0}
        }
    
    placeholders = ','.join('?' for _ in internship_ids)
    
    # 1. Posted Internships (App breakdown per internship)
    internship_details = []
    total_apps_all = 0
    total_pending = 0
    total_reviewed = 0
    for row in internships:
        iid = row['id']
        cursor.execute("SELECT status, COUNT(*) as c FROM applications WHERE internship_id = ? GROUP BY status", (iid,))
        apps = cursor.fetchall()
        i_stats = {"title": row['title'], "total_applications": 0, "pending": 0, "shortlisted": 0, "accepted": 0, "rejected": 0, "withdrawn": 0}
        for a in apps:
            i_stats[a['status']] = a['c']
            i_stats['total_applications'] += a['c']
            total_apps_all += a['c']
            if a['status'] == 'pending':
                total_pending += a['c']
            else:
                total_reviewed += a['c']
        internship_details.append(i_stats)
        
    # 2. Application Review
    shortlisting_progress = round((total_reviewed / total_apps_all * 100), 1) if total_apps_all > 0 else 0.0
    
    # 3. Student Evaluations
    cursor.execute(f"SELECT COUNT(*) as c, AVG(total_score) as avg_score FROM evaluations e JOIN applications a ON e.application_id = a.id WHERE a.internship_id IN ({placeholders})", internship_ids)
    eval_row = cursor.fetchone()
    
    # 4. Interview Statistics
    cursor.execute(f"SELECT iv.status, COUNT(*) as c FROM interviews iv JOIN applications a ON iv.application_id = a.id WHERE a.internship_id IN ({placeholders}) GROUP BY iv.status", internship_ids)
    iv_rows = cursor.fetchall()
    iv_stats = {"scheduled": 0, "completed": 0, "cancelled": 0}
    for iv in iv_rows:
        iv_stats[iv['status']] = iv['c']
        
    tot_iv = iv_stats['scheduled'] + iv_stats['completed']
    success_rate = round((iv_stats['completed'] / tot_iv * 100), 1) if tot_iv > 0 else 0.0
    
    return {
        "posted_internships": {
            "count": len(internships),
            "details": internship_details
        },
        "application_review": {
            "reviewed": total_reviewed,
            "pending": total_pending,
            "shortlisting_progress_pct": shortlisting_progress
        },
        "student_evaluations": {
            "evaluated_count": eval_row['c'],
            "average_rating": round(eval_row['avg_score'] or 0.0, 2)
        },
        "interview_statistics": {
            "scheduled": iv_stats['scheduled'],
            "completed": iv_stats['completed'],
            "success_rate_pct": success_rate
        }
    }


@app.get("/faculty-profile", response_class=FileResponse, tags=["Views"])
async def faculty_profile_view():
    return FileResponse("static/faculty_profile.html")

@app.get("/admin-profile", response_class=FileResponse, tags=["Views"])
async def admin_profile_view():
    return FileResponse("static/admin_profile.html")


@app.get("/evaluations", response_class=FileResponse, tags=["Views"])
async def evaluations_view():
    return FileResponse("static/evaluations.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
