import sqlite3

db_path = 'internship_system.db'

def reset_database():
    try:
        conn = sqlite3.connect(db_path, timeout=10)
        c = conn.cursor()
        
        c.execute('PRAGMA foreign_keys=OFF;')
        
        tables = [
            'interviews', 'applications', 'evaluations', 'internships', 
            'system_feedback', 'company_feedback', 'student_feedback', 
            'faculty_internship_feedback', 'students', 'faculty', 'admins', 
            'companies', 'users'
        ]
        
        for t in tables:
            c.execute(f"DELETE FROM {t};")
            
        c.execute("DELETE FROM sqlite_sequence;")
        
        admin_email = "admin@system.com"
        admin_pass = "Admin123!"
        
        c.execute('''
            INSERT INTO users (email, password_hash, role, is_active)
            VALUES (?, ?, 'admin', 1)
        ''', (admin_email, admin_pass))
        
        admin_id = c.lastrowid
        
        c.execute('''
            INSERT INTO admins (id, first_name, last_name, phone)
            VALUES (?, 'System', 'Administrator', '555-0000')
        ''', (admin_id,))
        
        c.execute('PRAGMA foreign_keys=ON;')
        conn.commit()
        conn.close()
        print("SUCCESS RESET")
    except Exception as e:
        print("ERROR:", e)
    
if __name__ == '__main__':
    reset_database()
