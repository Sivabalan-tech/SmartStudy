#!/usr/bin/env python3
"""
Migration script to move data from JSON files to SQLite database
"""

import json
import os
import sys
from datetime import datetime

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.database_service import database_service

def migrate_users():
    """Migrate users from JSON to database"""
    if os.path.exists('data/users.json'):
        with open('data/users.json', 'r') as f:
            users = json.load(f)
        
        for user in users:
            try:
                database_service.create_user({
                    'username': user.get('username', ''),
                    'email': user.get('email', ''),
                    'password_hash': user.get('password_hash', ''),
                    'role': user.get('role', 'student'),
                    'register_number': user.get('register_number'),
                    'full_name': user.get('full_name')
                })
                print(f"Migrated user: {user.get('username', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating user {user.get('username', 'Unknown')}: {e}")

def migrate_feedback():
    """Migrate feedback from JSON to database"""
    if os.path.exists('data/feedback.json'):
        with open('data/feedback.json', 'r') as f:
            feedback_list = json.load(f)
        
        for feedback in feedback_list:
            try:
                database_service.create_feedback({
                    'student_register_number': feedback.get('student_register_number', ''),
                    'teacher_id': feedback.get('teacher_id', ''),
                    'feedback_text': feedback.get('feedback_text', ''),
                    'feedback_type': feedback.get('feedback_type', 'general'),
                    'score': feedback.get('score'),
                    'subject': feedback.get('subject'),
                    'related_id': feedback.get('related_id'),
                    'teacher_name': feedback.get('teacher_name')
                })
                print(f"Migrated feedback for student: {feedback.get('student_register_number', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating feedback {feedback.get('feedback_id', 'Unknown')}: {e}")

def migrate_quiz_history():
    """Migrate quiz history from JSON to database"""
    if os.path.exists('data/quiz_history.json'):
        with open('data/quiz_history.json', 'r') as f:
            quiz_history = json.load(f)
        
        for quiz in quiz_history:
            try:
                database_service.create_quiz_history({
                    'student_register_number': quiz.get('student_register_number', ''),
                    'quiz_id': quiz.get('quiz_id', ''),
                    'subject': quiz.get('subject', ''),
                    'questions_count': quiz.get('questions_count', 0),
                    'correct_answers': quiz.get('correct_answers', 0),
                    'score': quiz.get('score', 0),
                    'time_taken': quiz.get('time_taken', 0),
                    'difficulty': quiz.get('difficulty', 'medium'),
                    'questions': quiz.get('questions', []),
                    'answers': quiz.get('answers', []),
                    'correct_answers_list': quiz.get('correct_answers_list', [])
                })
                print(f"Migrated quiz for student: {quiz.get('student_register_number', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating quiz {quiz.get('id', 'Unknown')}: {e}")

def migrate_coding_history():
    """Migrate coding history from JSON to database"""
    if os.path.exists('data/coding_history.json'):
        with open('data/coding_history.json', 'r') as f:
            coding_history = json.load(f)
        
        for coding in coding_history:
            try:
                database_service.create_coding_history({
                    'student_register_number': coding.get('student_register_number', ''),
                    'challenge_id': coding.get('challenge_id', ''),
                    'language': coding.get('language', ''),
                    'difficulty': coding.get('difficulty', 'medium'),
                    'code': coding.get('code', ''),
                    'output': coding.get('output'),
                    'error': coding.get('error'),
                    'execution_time': coding.get('execution_time'),
                    'memory_usage': coding.get('memory_usage'),
                    'test_cases_passed': coding.get('test_cases_passed'),
                    'total_test_cases': coding.get('total_test_cases'),
                    'score': coding.get('score')
                })
                print(f"Migrated coding challenge for student: {coding.get('student_register_number', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating coding {coding.get('id', 'Unknown')}: {e}")

def migrate_communication_history():
    """Migrate communication history from JSON to database"""
    if os.path.exists('data/communication_history.json'):
        with open('data/communication_history.json', 'r') as f:
            comm_history = json.load(f)
        
        for comm in comm_history:
            try:
                database_service.create_communication_history({
                    'student_register_number': comm.get('student_register_number', ''),
                    'transcription': comm.get('transcription', ''),
                    'clarity': comm.get('clarity'),
                    'confidence': comm.get('confidence'),
                    'articulation': comm.get('articulation'),
                    'feedback': comm.get('feedback'),
                    'suggestions': comm.get('suggestions'),
                    'analysis': comm.get('analysis', {}),
                    'type': comm.get('type', 'communication_skills')
                })
                print(f"Migrated communication assessment for student: {comm.get('student_register_number', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating communication {comm.get('id', 'Unknown')}: {e}")

def migrate_notifications():
    """Migrate notifications from JSON to database"""
    if os.path.exists('data/notifications.json'):
        with open('data/notifications.json', 'r') as f:
            notifications = json.load(f)
        
        for notification in notifications:
            try:
                database_service.create_notification({
                    'user_id': notification.get('user_id', ''),
                    'title': notification.get('title', ''),
                    'message': notification.get('message', ''),
                    'type': notification.get('type', 'system')
                })
                print(f"Migrated notification: {notification.get('title', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating notification {notification.get('id', 'Unknown')}: {e}")

def migrate_study_logs():
    """Migrate study logs from JSON to database"""
    if os.path.exists('data/study_logs.json'):
        with open('data/study_logs.json', 'r') as f:
            study_logs = json.load(f)
        
        for log in study_logs:
            try:
                database_service.create_study_log({
                    'student_register_number': log.get('student_register_number', ''),
                    'activity_type': log.get('activity_type', 'study'),
                    'duration': log.get('duration', 0),
                    'subject': log.get('subject'),
                    'details': log.get('details', {})
                })
                print(f"Migrated study log for student: {log.get('student_register_number', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating study log {log.get('id', 'Unknown')}: {e}")

def main():
    """Main migration function"""
    print("Starting data migration from JSON to SQLite...")
    
    # Initialize database
    from models.database_models import db
    db.create_tables()
    print("Database tables created successfully.")
    
    # Migrate all data
    print("\nMigrating users...")
    migrate_users()
    
    print("\nMigrating feedback...")
    migrate_feedback()
    
    print("\nMigrating quiz history...")
    migrate_quiz_history()
    
    print("\nMigrating coding history...")
    migrate_coding_history()
    
    print("\nMigrating communication history...")
    migrate_communication_history()
    
    print("\nMigrating notifications...")
    migrate_notifications()
    
    print("\nMigrating study logs...")
    migrate_study_logs()
    
    print("\nMigration completed successfully!")
    print("Your data has been migrated from JSON files to SQLite database.")
    print("The database is located at: database/study_buddy.db")

if __name__ == "__main__":
    main()
