#!/usr/bin/env python3
"""
Database initialization script for Study Buddy application
Creates SQLite database and all necessary tables
"""

import sqlite3
import os
from datetime import datetime

def create_database():
    """Create SQLite database and all tables"""
    
    # Create database directory if it doesn't exist
    os.makedirs("database", exist_ok=True)
    
    # Database file path
    db_path = "database/study_buddy.db"
    
    # Remove existing database if it exists (for fresh start)
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # Connect to database (creates it if it doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON")
    
    # Create tables
    
    # Users table
    cursor.execute('''
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('student', 'teacher', 'admin')),
            register_number TEXT UNIQUE,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Feedback table
    cursor.execute('''
        CREATE TABLE feedback (
            feedback_id TEXT PRIMARY KEY,
            student_register_number TEXT NOT NULL,
            teacher_id TEXT NOT NULL,
            feedback_text TEXT NOT NULL,
            feedback_type TEXT NOT NULL CHECK (feedback_type IN ('quiz', 'coding', 'communication', 'general')),
            score INTEGER CHECK (score >= 0 AND score <= 100),
            subject TEXT,
            related_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_read BOOLEAN DEFAULT FALSE,
            teacher_name TEXT,
            FOREIGN KEY (student_register_number) REFERENCES users(register_number),
            FOREIGN KEY (teacher_id) REFERENCES users(id)
        )
    ''')
    
    # Quiz history table
    cursor.execute('''
        CREATE TABLE quiz_history (
            id TEXT PRIMARY KEY,
            student_register_number TEXT NOT NULL,
            quiz_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            questions_count INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            score INTEGER NOT NULL CHECK (score >= 0 AND score <= 100),
            time_taken INTEGER NOT NULL,
            difficulty TEXT NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard')),
            questions TEXT NOT NULL,  -- JSON string
            answers TEXT NOT NULL,    -- JSON string
            correct_answers_list TEXT NOT NULL,  -- JSON string
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_register_number) REFERENCES users(register_number)
        )
    ''')
    
    # Coding history table
    cursor.execute('''
        CREATE TABLE coding_history (
            id TEXT PRIMARY KEY,
            student_register_number TEXT NOT NULL,
            challenge_id TEXT NOT NULL,
            language TEXT NOT NULL,
            difficulty TEXT NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard')),
            code TEXT NOT NULL,
            output TEXT,
            error TEXT,
            execution_time INTEGER,
            memory_usage INTEGER,
            test_cases_passed INTEGER,
            total_test_cases INTEGER,
            score INTEGER CHECK (score >= 0 AND score <= 100),
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_register_number) REFERENCES users(register_number)
        )
    ''')
    
    # Communication history table
    cursor.execute('''
        CREATE TABLE communication_history (
            id TEXT PRIMARY KEY,
            student_register_number TEXT NOT NULL,
            transcription TEXT NOT NULL,
            clarity INTEGER CHECK (clarity >= 0 AND clarity <= 100),
            confidence INTEGER CHECK (confidence >= 0 AND confidence <= 100),
            articulation INTEGER CHECK (articulation >= 0 AND articulation <= 100),
            feedback TEXT,
            suggestions TEXT,
            analysis TEXT,  -- JSON string
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            type TEXT NOT NULL DEFAULT 'communication_skills',
            FOREIGN KEY (student_register_number) REFERENCES users(register_number)
        )
    ''')
    
    # Notifications table
    cursor.execute('''
        CREATE TABLE notifications (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            type TEXT NOT NULL CHECK (type IN ('feedback', 'quiz_result', 'coding_result', 'communication_result', 'system')),
            is_read BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Study logs table
    cursor.execute('''
        CREATE TABLE study_logs (
            id TEXT PRIMARY KEY,
            student_register_number TEXT NOT NULL,
            activity_type TEXT NOT NULL CHECK (activity_type IN ('quiz', 'coding', 'communication', 'study')),
            duration INTEGER NOT NULL,  -- in minutes
            subject TEXT,
            details TEXT,  -- JSON string for additional details
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_register_number) REFERENCES users(register_number)
        )
    ''')
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX idx_feedback_student ON feedback(student_register_number)')
    cursor.execute('CREATE INDEX idx_feedback_teacher ON feedback(teacher_id)')
    cursor.execute('CREATE INDEX idx_feedback_type ON feedback(feedback_type)')
    cursor.execute('CREATE INDEX idx_quiz_student ON quiz_history(student_register_number)')
    cursor.execute('CREATE INDEX idx_quiz_subject ON quiz_history(subject)')
    cursor.execute('CREATE INDEX idx_coding_student ON coding_history(student_register_number)')
    cursor.execute('CREATE INDEX idx_communication_student ON communication_history(student_register_number)')
    cursor.execute('CREATE INDEX idx_notifications_user ON notifications(user_id)')
    cursor.execute('CREATE INDEX idx_study_logs_student ON study_logs(student_register_number)')
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print(f"Database created successfully at: {db_path}")
    print("Tables created: users, feedback, quiz_history, coding_history, communication_history, notifications, study_logs")

if __name__ == "__main__":
    create_database()
