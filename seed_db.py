import sqlite3
import datetime

db_path = 'internship_system.db'

def seed_database():
    try:
        with sqlite3.connect(db_path) as conn:
            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys = ON;")
            cursor = conn.cursor()

            print("Inserting Users...")
            # Insert Admin
            cursor.execute('''
                INSERT INTO users (email, password_hash, role) 
                VALUES ('admin@college.edu', 'hashed_pass_123!', 'admin')
            ''')
            admin_id = cursor.lastrowid
            cursor.execute('INSERT INTO admins (id, first_name, last_name) VALUES (?, ?, ?)', 
                          (admin_id, 'System', 'Administrator'))

            # Insert Faculty
            cursor.execute('''
                INSERT INTO users (email, password_hash, role) 
                VALUES ('prof.smith@college.edu', 'hashed_pass_123!', 'faculty')
            ''')
            faculty_id = cursor.lastrowid
            cursor.execute('INSERT INTO faculty (id, first_name, last_name, department) VALUES (?, ?, ?, ?)', 
                          (faculty_id, 'John', 'Smith', 'Computer Science'))

            # Insert Students
            cursor.execute('''
                INSERT INTO users (email, password_hash, role) 
                VALUES ('alice@student.college.edu', 'hashed_pass_123!', 'student')
            ''')
            student1_id = cursor.lastrowid
            cursor.execute('''
                INSERT INTO students (id, first_name, last_name, phone, department, gpa, resume_url) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student1_id, 'Alice', 'Johnson', '1234567890', 'Computer Science', 3.8, 'https://storage/alice_resume.pdf'))

            cursor.execute('''
                INSERT INTO users (email, password_hash, role) 
                VALUES ('bob@student.college.edu', 'hashed_pass_123!', 'student')
            ''')
            student2_id = cursor.lastrowid
            cursor.execute('''
                INSERT INTO students (id, first_name, last_name, phone, department, gpa, resume_url) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student2_id, 'Bob', 'Williams', '0987654321', 'Information Technology', 3.5, 'https://storage/bob_resume.pdf'))

            print("Inserting Company & Internship...")
            # Insert Company
            cursor.execute('''
                INSERT INTO companies (name, registration_number, location, contact_person_name, contact_person_email, contact_person_phone)
                VALUES ('Tech Innovations Inc', 'REG-98765', 'Silicon Valley, CA', 'Sarah Connor', 'hr@techinnovations.com', '5551234567')
            ''')
            company_id = cursor.lastrowid

            # Insert Internship
            today = datetime.date.today()
            start_date = today + datetime.timedelta(days=30)
            end_date = start_date + datetime.timedelta(days=90)
            deadline = today + datetime.timedelta(days=15)

            cursor.execute('''
                INSERT INTO internships (company_id, faculty_id, title, description, domain, duration_weeks, stipend, start_date, end_date, application_deadline)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (company_id, faculty_id, 'Software Engineering Intern', 'Work on exciting full-stack web applications.', 'Software Development', 12, 5000.00, start_date.isoformat(), end_date.isoformat(), deadline.isoformat()))
            internship_id = cursor.lastrowid

            print("Inserting Application & Interview...")
            # Insert Application
            cursor.execute('''
                INSERT INTO applications (student_id, internship_id, resume_url, cover_letter, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (student1_id, internship_id, 'https://storage/alice_resume.pdf', 'I am very interested in this role...', 'shortlisted'))
            application_id = cursor.lastrowid

            # Insert Interview
            interview_date = today + datetime.timedelta(days=20)
            cursor.execute('''
                INSERT INTO interviews (application_id, interview_date, interviewer_details, status)
                VALUES (?, ?, ?, ?)
            ''', (application_id, interview_date.isoformat(), 'Sarah Connor (HR Manager)', 'scheduled'))

            print("Inserting Feedback & Evaluations...")
            # Insert Faculty Evaluation
            cursor.execute('''
                INSERT INTO evaluations (application_id, evaluator_id, criteria, total_score, feedback)
                VALUES (?, ?, ?, ?, ?)
            ''', (application_id, faculty_id, '{"technical": 8, "communication": 9}', 8.5, 'Strong candidate with good fundamentals.'))

            # Commit the transaction
            conn.commit()
            print("Successfully seeded the database with sample data!")

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Exception in _query: {e}")

if __name__ == '__main__':
    seed_database()
