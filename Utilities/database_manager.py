import sqlite3
import pandas as pd
from datetime import datetime
import json
import hashlib
import secrets

class DatabaseManager:
    def __init__(self, db_path="Data/evaluations.db"):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def initialize(self):
        """Initialize database with user roles and questions"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        # Users table (Admin, Teacher, Student)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,  -- 'admin', 'teacher', 'student'
                full_name TEXT,
                email TEXT,
                created_at TEXT,
                last_login TEXT
            )
        ''')
        
        # Teachers table (extended info)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                user_id INTEGER PRIMARY KEY,
                department TEXT,
                subject TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Students table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                user_id INTEGER PRIMARY KEY,
                roll_number TEXT UNIQUE,
                class TEXT,
                year INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Questions table (created by teachers)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_text TEXT NOT NULL,
                subject TEXT,
                topic TEXT,
                difficulty TEXT,  -- easy, medium, hard
                marks INTEGER DEFAULT 10,
                created_by INTEGER,  -- teacher user_id
                created_at TEXT,
                ideal_answer TEXT,
                keywords TEXT,  -- JSON list of keywords
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        ''')
        
        # Student answers table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                question_id INTEGER,
                answer_text TEXT NOT NULL,
                submitted_at TEXT,
                evaluated_at TEXT,
                final_score REAL,
                confidence REAL,
                feedback TEXT,
                layer_scores TEXT,  -- JSON object
                is_evaluated INTEGER DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES users(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
            )
        ''')
        
        # Classes/Assignments table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                teacher_id INTEGER,
                created_at TEXT,
                due_date TEXT,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (teacher_id) REFERENCES users(id)
            )
        ''')
        
        # Assignment questions (many-to-many)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS assignment_questions (
                assignment_id INTEGER,
                question_id INTEGER,
                sequence INTEGER,
                PRIMARY KEY (assignment_id, question_id),
                FOREIGN KEY (assignment_id) REFERENCES assignments(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
            )
        ''')
        
        # Student assignments (track completion)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_assignments (
                student_id INTEGER,
                assignment_id INTEGER,
                started_at TEXT,
                completed_at TEXT,
                total_score REAL,
                status TEXT DEFAULT 'not_started',
                PRIMARY KEY (student_id, assignment_id),
                FOREIGN KEY (student_id) REFERENCES users(id),
                FOREIGN KEY (assignment_id) REFERENCES assignments(id)
            )
        ''')
        
        self.conn.commit()
        print("✅ Database with user roles initialized")
        
        # Create default admin user
        self.create_default_users()
    
    def create_default_users(self):
        """Create default admin, teacher, and student accounts"""
        # Default Admin (username: admin, password: admin123)
        admin_hash = self.hash_password("admin123")
        self.cursor.execute('''
            INSERT OR IGNORE INTO users (username, password_hash, role, full_name, created_at) 
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', admin_hash, 'admin', 'System Administrator', datetime.now().isoformat()))
        
        # Default Teacher (username: teacher, password: teacher123)
        teacher_hash = self.hash_password("teacher123")
        self.cursor.execute('''
            INSERT OR IGNORE INTO users (username, password_hash, role, full_name, created_at) 
            VALUES (?, ?, ?, ?, ?)
        ''', ('teacher', teacher_hash, 'teacher', 'Demo Teacher', datetime.now().isoformat()))
        
        # Default Student (username: student, password: student123)
        student_hash = self.hash_password("student123")
        self.cursor.execute('''
            INSERT OR IGNORE INTO users (username, password_hash, role, full_name, created_at) 
            VALUES (?, ?, ?, ?, ?)
        ''', ('student', student_hash, 'student', 'Demo Student', datetime.now().isoformat()))
        
        self.conn.commit()
        print("✅ Default users created")
        
        # Add sample questions if none exist
        self.create_sample_questions()
    
    def create_sample_questions(self):
        """Create sample questions for demo"""
        self.cursor.execute("SELECT COUNT(*) FROM questions")
        if self.cursor.fetchone()[0] == 0:
            sample_questions = [
                ("What is machine learning?", "Computer Science", "AI", "easy", 10, 
                 "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed."),
                ("Explain the process of photosynthesis", "Biology", "Plant Biology", "medium", 10,
                 "Photosynthesis is the process by which green plants use sunlight to synthesize nutrients from carbon dioxide and water, producing oxygen as a byproduct."),
                ("What are the advantages of renewable energy?", "Environmental Science", "Energy", "medium", 10,
                 "Renewable energy sources offer advantages including reduced emissions, sustainability, and lower long-term costs."),
                ("Compare and contrast supervised and unsupervised learning", "Computer Science", "AI", "hard", 15,
                 "Supervised learning uses labeled data for prediction, while unsupervised learning finds patterns in unlabeled data for clustering."),
                ("Define Newton's first law of motion", "Physics", "Mechanics", "easy", 10,
                 "An object at rest stays at rest, and an object in motion stays in motion unless acted upon by an external force.")
            ]
            
            for q_text, subject, topic, difficulty, marks, ideal in sample_questions:
                self.cursor.execute('''
                    INSERT INTO questions (question_text, subject, topic, difficulty, marks, created_by, created_at, ideal_answer)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (q_text, subject, topic, difficulty, marks, 2, datetime.now().isoformat(), ideal))
            
            self.conn.commit()
            print("✅ Sample questions created")
    
    def hash_password(self, password: str) -> str:
        """Hash password for storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_user(self, username: str, password: str) -> dict:
        """Verify user login"""
        password_hash = self.hash_password(password)
        
        self.cursor.execute('''
            SELECT id, username, role, full_name FROM users 
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        user = self.cursor.fetchone()
        
        if user:
            user_id, username, role, full_name = user
            # Update last login
            self.cursor.execute('''
                UPDATE users SET last_login = ? WHERE id = ?
            ''', (datetime.now().isoformat(), user_id))
            self.conn.commit()
            
            return {
                'id': user_id,
                'username': username,
                'role': role,
                'full_name': full_name,
                'login_success': True
            }
        
        return {'login_success': False, 'error': 'Invalid credentials'}
    
    def get_questions_for_student(self, student_id: int, assignment_id: int = None):
        """Get questions available for a student"""
        if assignment_id:
            # Get questions from specific assignment
            self.cursor.execute('''
                SELECT q.id, q.question_text, q.subject, q.topic, q.difficulty, q.marks,
                       sa.answer_text, sa.final_score, sa.feedback
                FROM questions q
                JOIN assignment_questions aq ON q.id = aq.question_id
                LEFT JOIN student_answers sa ON q.id = sa.question_id AND sa.student_id = ?
                WHERE aq.assignment_id = ?
                ORDER BY aq.sequence
            ''', (student_id, assignment_id))
        else:
            # Get all questions
            self.cursor.execute('''
                SELECT q.id, q.question_text, q.subject, q.topic, q.difficulty, q.marks,
                       sa.answer_text, sa.final_score, sa.feedback
                FROM questions q
                LEFT JOIN student_answers sa ON q.id = sa.question_id AND sa.student_id = ?
                ORDER BY q.id
            ''', (student_id,))
        
        questions = []
        for row in self.cursor.fetchall():
            questions.append({
                'id': row[0],
                'question_text': row[1],
                'subject': row[2],
                'topic': row[3],
                'difficulty': row[4],
                'marks': row[5],
                'student_answer': row[6],
                'score': row[7],
                'feedback': row[8],
                'answered': row[6] is not None
            })
        
        return questions
    
    def get_teacher_questions(self, teacher_id: int):
        """Get all questions created by a teacher"""
        self.cursor.execute('''
            SELECT q.id, q.question_text, q.subject, q.topic, q.difficulty, q.marks, 
                   q.created_at, q.ideal_answer,
                   COUNT(sa.id) as answer_count,
                   AVG(sa.final_score) as avg_score
            FROM questions q
            LEFT JOIN student_answers sa ON q.id = sa.question_id
            WHERE q.created_by = ?
            GROUP BY q.id
            ORDER BY q.created_at DESC
        ''', (teacher_id,))
        
        questions = []
        for row in self.cursor.fetchall():
            questions.append({
                'id': row[0],
                'question_text': row[1],
                'subject': row[2],
                'topic': row[3],
                'difficulty': row[4],
                'marks': row[5],
                'created_at': row[6],
                'ideal_answer': row[7],
                'answer_count': row[8] or 0,
                'avg_score': round(row[9], 2) if row[9] else 0
            })
        
        return questions
    
    def submit_student_answer(self, student_id: int, question_id: int, answer_text: str):
        """Submit and evaluate student answer"""
        # Get ideal answer from question
        self.cursor.execute('SELECT ideal_answer FROM questions WHERE id = ?', (question_id,))
        question = self.cursor.fetchone()
        
        if not question:
            return {'error': 'Question not found'}
        
        ideal_answer = question[0]
        
        # Evaluate answer (you'll integrate your evaluator here)
        # For now, placeholder evaluation
        from Advanced_Core.advanced_evaluator import AdvancedAnswerEvaluator
        evaluator = AdvancedAnswerEvaluator()
        
        # Get question text for evaluation
        self.cursor.execute('SELECT question_text FROM questions WHERE id = ?', (question_id,))
        question_text = self.cursor.fetchone()[0]
        
        # Run evaluation
        result = evaluator.evaluate(question_text, ideal_answer, answer_text)
        
        # Store answer
        submitted_at = datetime.now().isoformat()
        self.cursor.execute('''
            INSERT INTO student_answers 
            (student_id, question_id, answer_text, submitted_at, evaluated_at,
             final_score, confidence, feedback, layer_scores, is_evaluated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            student_id, question_id, answer_text, submitted_at, submitted_at,
            result['final_score'], result['confidence'], result['feedback'],
            json.dumps(result['layer_scores']), 1
        ))
        
        self.conn.commit()
        
        return {
            'success': True,
            'score': result['final_score'],
            'feedback': result['feedback'],
            'confidence': result['confidence'],
            'submission_id': self.cursor.lastrowid
        }
    
    def create_assignment(self, teacher_id: int, title: str, description: str, question_ids: list, due_date: str = None):
        """Create new assignment"""
        created_at = datetime.now().isoformat()
        
        self.cursor.execute('''
            INSERT INTO assignments (title, description, teacher_id, created_at, due_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, description, teacher_id, created_at, due_date))
        
        assignment_id = self.cursor.lastrowid
        
        # Add questions to assignment
        for seq, q_id in enumerate(question_ids, 1):
            self.cursor.execute('''
                INSERT INTO assignment_questions (assignment_id, question_id, sequence)
                VALUES (?, ?, ?)
            ''', (assignment_id, q_id, seq))
        
        self.conn.commit()
        
        return assignment_id
    
    def get_student_assignments(self, student_id: int):
        """Get assignments for a student"""
        self.cursor.execute('''
            SELECT a.id, a.title, a.description, a.created_at, a.due_date,
                   u.full_name as teacher_name,
                   sa.status, sa.total_score
            FROM assignments a
            JOIN users u ON a.teacher_id = u.id
            LEFT JOIN student_assignments sa ON a.id = sa.assignment_id AND sa.student_id = ?
            WHERE a.is_active = 1
            ORDER BY a.due_date ASC
        ''', (student_id,))
        
        assignments = []
        for row in self.cursor.fetchall():
            assignments.append({
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'created_at': row[3],
                'due_date': row[4],
                'teacher_name': row[5],
                'status': row[6] or 'not_started',
                'score': row[7]
            })
        
        return assignments
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

        def create_question(self, teacher_id: int, question_text: str, subject: str, 
                       topic: str, difficulty: str, marks: int, ideal_answer: str, 
                       keywords: str = None):
                    """Create a new question"""
        created_at = datetime.now().isoformat()
        
        self.cursor.execute('''
            INSERT INTO questions 
            (question_text, subject, topic, difficulty, marks, created_by, created_at, ideal_answer, keywords)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (question_text, subject, topic, difficulty, marks, teacher_id, created_at, ideal_answer, keywords))
        
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_student_answers(self, student_id: int):
        """Get all answers by a student"""
        self.cursor.execute('''
            SELECT q.question_text, sa.answer_text, sa.final_score, sa.feedback, 
                   sa.submitted_at, q.subject
            FROM student_answers sa
            JOIN questions q ON sa.question_id = q.id
            WHERE sa.student_id = ?
            ORDER BY sa.submitted_at DESC
        ''', (student_id,))
        
        answers = []
        for row in self.cursor.fetchall():
            answers.append({
                'question': row[0],
                'answer': row[1],
                'score': row[2],
                'feedback': row[3],
                'submitted_at': row[4],
                'subject': row[5]
            })
        
        return answers