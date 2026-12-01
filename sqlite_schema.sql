-- SQLite Schema for College Internship Management System

DROP TABLE IF EXISTS system_feedback;
DROP TABLE IF EXISTS company_feedback;
DROP TABLE IF EXISTS student_feedback;
DROP TABLE IF EXISTS evaluations;
DROP TABLE IF EXISTS interviews;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS internships;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS admins;
DROP TABLE IF EXISTS faculty;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS users;

-- USERS TABLE 
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'faculty', 'student')),
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- STUDENTS TABLE
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    phone TEXT,
    department TEXT NOT NULL,
    gpa REAL CHECK (gpa >= 0.0 AND gpa <= 4.0),
    resume_url TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(id) REFERENCES users(id) ON DELETE CASCADE
);

-- FACULTY TABLE
CREATE TABLE faculty (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    department TEXT NOT NULL,
    FOREIGN KEY(id) REFERENCES users(id) ON DELETE CASCADE
);

-- ADMINS TABLE
CREATE TABLE admins (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    FOREIGN KEY(id) REFERENCES users(id) ON DELETE CASCADE
);

-- COMPANIES TABLE
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    registration_number TEXT UNIQUE NOT NULL,
    location TEXT NOT NULL,
    contact_person_name TEXT NOT NULL,
    contact_person_email TEXT NOT NULL,
    contact_person_phone TEXT,
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- INTERNSHIPS TABLE
CREATE TABLE internships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    faculty_id INTEGER,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    domain TEXT NOT NULL,
    duration_weeks INTEGER NOT NULL CHECK (duration_weeks >= 4 AND duration_weeks <= 24),
    stipend REAL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    application_deadline DATE NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY(faculty_id) REFERENCES faculty(id) ON DELETE SET NULL,
    CONSTRAINT valid_dates CHECK (start_date < end_date)
);

-- APPLICATIONS TABLE
CREATE TABLE applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    internship_id INTEGER NOT NULL,
    resume_url TEXT NOT NULL,
    cover_letter TEXT,
    qualifications TEXT,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'shortlisted', 'rejected', 'accepted', 'withdrawn')),
    applied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY(internship_id) REFERENCES internships(id) ON DELETE CASCADE,
    UNIQUE(student_id, internship_id) 
);

-- INTERVIEWS TABLE
CREATE TABLE interviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER NOT NULL,
    interview_date DATETIME NOT NULL,
    interviewer_details TEXT NOT NULL,
    status TEXT DEFAULT 'scheduled', 
    feedback TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(application_id) REFERENCES applications(id) ON DELETE CASCADE
);

-- EVALUATIONS TABLE
CREATE TABLE evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER NOT NULL,
    evaluator_id INTEGER NOT NULL,
    criteria TEXT NOT NULL, -- Stored as JSON string
    total_score REAL,
    feedback TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(application_id) REFERENCES applications(id) ON DELETE CASCADE,
    FOREIGN KEY(evaluator_id) REFERENCES faculty(id)
);

-- STUDENT FEEDBACK
CREATE TABLE student_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    internship_id INTEGER NOT NULL,
    company_culture_rating INTEGER CHECK (company_culture_rating BETWEEN 1 AND 5),
    mentorship_rating INTEGER CHECK (mentorship_rating BETWEEN 1 AND 5),
    learning_rating INTEGER CHECK (learning_rating BETWEEN 1 AND 5),
    environment_rating INTEGER CHECK (environment_rating BETWEEN 1 AND 5),
    overall_rating INTEGER CHECK (overall_rating BETWEEN 1 AND 5),
    comments TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY(internship_id) REFERENCES internships(id) ON DELETE CASCADE
);

-- COMPANY FEEDBACK
CREATE TABLE company_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    technical_skills_rating INTEGER CHECK (technical_skills_rating BETWEEN 1 AND 5),
    soft_skills_rating INTEGER CHECK (soft_skills_rating BETWEEN 1 AND 5),
    punctuality_rating INTEGER CHECK (punctuality_rating BETWEEN 1 AND 5),
    teamwork_rating INTEGER CHECK (teamwork_rating BETWEEN 1 AND 5),
    learning_ability_rating INTEGER CHECK (learning_ability_rating BETWEEN 1 AND 5),
    hire_fulltime_likelihood INTEGER CHECK (hire_fulltime_likelihood BETWEEN 1 AND 5),
    comments TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- SYSTEM FEEDBACK
CREATE TABLE system_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    feedback_type TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT DEFAULT 'open', 
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);
