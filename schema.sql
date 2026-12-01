-- SQL Schema for College Internship Management System
-- Target Database: PostgreSQL

-- Drop existing tables/types if they exist (useful for re-running the script)
DROP TABLE IF EXISTS system_feedback CASCADE;
DROP TABLE IF EXISTS company_feedback CASCADE;
DROP TABLE IF EXISTS student_feedback CASCADE;
DROP TABLE IF EXISTS evaluations CASCADE;
DROP TABLE IF EXISTS interviews CASCADE;
DROP TABLE IF EXISTS applications CASCADE;
DROP TABLE IF EXISTS internships CASCADE;
DROP TABLE IF EXISTS companies CASCADE;
DROP TABLE IF EXISTS admins CASCADE;
DROP TABLE IF EXISTS faculty CASCADE;
DROP TABLE IF EXISTS students CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TYPE IF EXISTS application_status CASCADE;
DROP TYPE IF EXISTS user_role CASCADE;

-- Enums for specific statuses and roles
CREATE TYPE user_role AS ENUM ('admin', 'faculty', 'student');
CREATE TYPE application_status AS ENUM ('pending', 'shortlisted', 'rejected', 'accepted', 'withdrawn');

-- USERS TABLE (Base table for Authentication & Authorization)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    password_hash VARCHAR(255) NOT NULL,
    role user_role NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- STUDENTS TABLE
CREATE TABLE students (
    id INT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) CHECK (phone ~ '^\+?[1-9]\d{9,14}$'),
    department VARCHAR(100) NOT NULL,
    gpa DECIMAL(3,2) CHECK (gpa >= 0.0 AND gpa <= 4.0),
    resume_url VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- FACULTY TABLE
CREATE TABLE faculty (
    id INT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL
);

-- ADMINS TABLE
CREATE TABLE admins (
    id INT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL
);

-- COMPANIES TABLE
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    registration_number VARCHAR(100) UNIQUE NOT NULL,
    location VARCHAR(255) NOT NULL,
    contact_person_name VARCHAR(100) NOT NULL,
    contact_person_email VARCHAR(255) NOT NULL,
    contact_person_phone VARCHAR(15),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- INTERNSHIPS TABLE
CREATE TABLE internships (
    id SERIAL PRIMARY KEY,
    company_id INT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    faculty_id INT REFERENCES faculty(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    domain VARCHAR(100) NOT NULL,
    duration_weeks INT NOT NULL CHECK (duration_weeks >= 4 AND duration_weeks <= 24),
    stipend DECIMAL(10,2),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    application_deadline DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_dates CHECK (start_date < end_date)
);

-- APPLICATIONS TABLE
CREATE TABLE applications (
    id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    internship_id INT NOT NULL REFERENCES internships(id) ON DELETE CASCADE,
    resume_url VARCHAR(255) NOT NULL,
    cover_letter TEXT,
    qualifications TEXT,
    status application_status DEFAULT 'pending',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, internship_id) 
);

-- INTERVIEWS TABLE
CREATE TABLE interviews (
    id SERIAL PRIMARY KEY,
    application_id INT NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
    interview_date TIMESTAMP NOT NULL,
    interviewer_details VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'scheduled', 
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- EVALUATIONS TABLE
CREATE TABLE evaluations (
    id SERIAL PRIMARY KEY,
    application_id INT NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
    evaluator_id INT NOT NULL REFERENCES faculty(id),
    criteria JSONB NOT NULL,
    total_score DECIMAL(5,2),
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- STUDENT FEEDBACK
CREATE TABLE student_feedback (
    id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    internship_id INT NOT NULL REFERENCES internships(id) ON DELETE CASCADE,
    company_culture_rating INT CHECK (company_culture_rating BETWEEN 1 AND 5),
    mentorship_rating INT CHECK (mentorship_rating BETWEEN 1 AND 5),
    learning_rating INT CHECK (learning_rating BETWEEN 1 AND 5),
    environment_rating INT CHECK (environment_rating BETWEEN 1 AND 5),
    overall_rating INT CHECK (overall_rating BETWEEN 1 AND 5),
    comments TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- COMPANY FEEDBACK
CREATE TABLE company_feedback (
    id SERIAL PRIMARY KEY,
    company_id INT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    student_id INT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    technical_skills_rating INT CHECK (technical_skills_rating BETWEEN 1 AND 5),
    soft_skills_rating INT CHECK (soft_skills_rating BETWEEN 1 AND 5),
    punctuality_rating INT CHECK (punctuality_rating BETWEEN 1 AND 5),
    teamwork_rating INT CHECK (teamwork_rating BETWEEN 1 AND 5),
    learning_ability_rating INT CHECK (learning_ability_rating BETWEEN 1 AND 5),
    hire_fulltime_likelihood INT CHECK (hire_fulltime_likelihood BETWEEN 1 AND 5),
    comments TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SYSTEM FEEDBACK
CREATE TABLE system_feedback (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    feedback_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'open', 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
