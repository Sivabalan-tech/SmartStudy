"""
Database models for SQLite ORM using SQLAlchemy
"""

from sqlalchemy import create_engine, Column, String, Integer, Boolean, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # 'student', 'teacher', 'admin'
    register_number = Column(String, unique=True)
    full_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    feedback_given = relationship("Feedback", foreign_keys="Feedback.teacher_id", back_populates="teacher")
    feedback_received = relationship("Feedback", foreign_keys="Feedback.student_register_number", back_populates="student")
    quiz_history = relationship("QuizHistory", back_populates="student")
    coding_history = relationship("CodingHistory", back_populates="student")
    communication_history = relationship("CommunicationHistory", back_populates="student")
    notifications = relationship("Notification", back_populates="user")
    study_logs = relationship("StudyLog", back_populates="student")

class Feedback(Base):
    __tablename__ = 'feedback'
    
    feedback_id = Column(String, primary_key=True)
    student_register_number = Column(String, ForeignKey('users.register_number'), nullable=False)
    teacher_id = Column(String, ForeignKey('users.id'), nullable=False)
    feedback_text = Column(Text, nullable=False)
    feedback_type = Column(String, nullable=False)  # 'quiz', 'coding', 'communication', 'general'
    score = Column(Integer)  # 0-100
    subject = Column(String)
    related_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_read = Column(Boolean, default=False)
    teacher_name = Column(String)
    
    # Relationships
    student = relationship("User", foreign_keys=[student_register_number], back_populates="feedback_received")
    teacher = relationship("User", foreign_keys=[teacher_id], back_populates="feedback_given")

class QuizHistory(Base):
    __tablename__ = 'quiz_history'
    
    id = Column(String, primary_key=True)
    student_register_number = Column(String, ForeignKey('users.register_number'), nullable=False)
    quiz_id = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    questions_count = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    score = Column(Integer, nullable=False)  # 0-100
    time_taken = Column(Integer, nullable=False)  # in seconds
    difficulty = Column(String, nullable=False)  # 'easy', 'medium', 'hard'
    questions = Column(Text, nullable=False)  # JSON string
    answers = Column(Text, nullable=False)  # JSON string
    correct_answers_list = Column(Text, nullable=False)  # JSON string
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("User", back_populates="quiz_history")

class CodingHistory(Base):
    __tablename__ = 'coding_history'
    
    id = Column(String, primary_key=True)
    student_register_number = Column(String, ForeignKey('users.register_number'), nullable=False)
    challenge_id = Column(String, nullable=False)
    language = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)  # 'easy', 'medium', 'hard'
    code = Column(Text, nullable=False)
    output = Column(Text)
    error = Column(Text)
    execution_time = Column(Integer)  # in milliseconds
    memory_usage = Column(Integer)  # in KB
    test_cases_passed = Column(Integer)
    total_test_cases = Column(Integer)
    score = Column(Integer)  # 0-100
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("User", back_populates="coding_history")

class CommunicationHistory(Base):
    __tablename__ = 'communication_history'
    
    id = Column(String, primary_key=True)
    student_register_number = Column(String, ForeignKey('users.register_number'), nullable=False)
    transcription = Column(Text, nullable=False)
    clarity = Column(Integer)  # 0-100
    confidence = Column(Integer)  # 0-100
    articulation = Column(Integer)  # 0-100
    feedback = Column(Text)
    suggestions = Column(Text)
    analysis = Column(Text)  # JSON string
    timestamp = Column(DateTime, default=datetime.utcnow)
    type = Column(String, default='communication_skills')
    
    # Relationships
    student = relationship("User", back_populates="communication_history")

class Notification(Base):
    __tablename__ = 'notifications'
    
    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey('users.id'), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String, nullable=False)  # 'feedback', 'quiz_result', 'coding_result', 'communication_result', 'system'
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="notifications")

class StudyLog(Base):
    __tablename__ = 'study_logs'
    
    id = Column(String, primary_key=True)
    student_register_number = Column(String, ForeignKey('users.register_number'), nullable=False)
    activity_type = Column(String, nullable=False)  # 'quiz', 'coding', 'communication', 'study'
    duration = Column(Integer, nullable=False)  # in minutes
    subject = Column(String)
    details = Column(Text)  # JSON string for additional details
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("User", back_populates="study_logs")

# Database connection and session management
class Database:
    def __init__(self, db_url="sqlite:///database/study_buddy.db"):
        self.engine = create_engine(db_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
    def create_tables(self):
        """Create all tables in the database"""
        Base.metadata.create_all(bind=self.engine)
        
    def get_session(self):
        """Get a database session"""
        return self.SessionLocal()
        
    def close_session(self, session):
        """Close a database session"""
        session.close()

# Global database instance
db = Database()
