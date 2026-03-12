"""
Database service layer for SQLite operations
Provides CRUD operations for all database models
"""

import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models.database_models import db, User, Feedback, QuizHistory, CodingHistory, CommunicationHistory, Notification, StudyLog

class DatabaseService:
    def __init__(self):
        self.db = db
        
    def get_session(self) -> Session:
        """Get a database session"""
        return self.db.get_session()
    
    # User operations
    def create_user(self, user_data: Dict[str, Any]) -> User:
        """Create a new user"""
        session = self.get_session()
        try:
            user = User(
                id=str(uuid.uuid4()),
                username=user_data['username'],
                email=user_data['email'],
                password_hash=user_data['password_hash'],
                role=user_data['role'],
                register_number=user_data.get('register_number'),
                full_name=user_data.get('full_name')
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            return user
        finally:
            session.close()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        session = self.get_session()
        try:
            return session.query(User).filter(User.username == username).first()
        finally:
            session.close()
    
    def get_user_by_register_number(self, register_number: str) -> Optional[User]:
        """Get user by register number"""
        session = self.get_session()
        try:
            return session.query(User).filter(User.register_number == register_number).first()
        finally:
            session.close()
    
    # Feedback operations
    def create_feedback(self, feedback_data: Dict[str, Any]) -> Feedback:
        """Create new feedback"""
        session = self.get_session()
        try:
            feedback = Feedback(
                feedback_id=str(uuid.uuid4()),
                student_register_number=feedback_data['student_register_number'],
                teacher_id=feedback_data['teacher_id'],
                feedback_text=feedback_data['feedback_text'],
                feedback_type=feedback_data['feedback_type'],
                score=feedback_data.get('score'),
                subject=feedback_data.get('subject'),
                related_id=feedback_data.get('related_id'),
                teacher_name=feedback_data.get('teacher_name')
            )
            session.add(feedback)
            session.commit()
            session.refresh(feedback)
            return feedback
        finally:
            session.close()
    
    def get_student_feedback(self, student_register_number: str, feedback_type: Optional[str] = None) -> List[Feedback]:
        """Get feedback for a student, optionally filtered by type"""
        session = self.get_session()
        try:
            query = session.query(Feedback).filter(Feedback.student_register_number == student_register_number)
            if feedback_type:
                query = query.filter(Feedback.feedback_type == feedback_type)
            return query.order_by(Feedback.created_at.desc()).all()
        finally:
            session.close()
    
    def mark_feedback_as_read(self, feedback_id: str) -> bool:
        """Mark feedback as read"""
        session = self.get_session()
        try:
            feedback = session.query(Feedback).filter(Feedback.feedback_id == feedback_id).first()
            if feedback:
                feedback.is_read = True
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    # Quiz history operations
    def create_quiz_history(self, quiz_data: Dict[str, Any]) -> QuizHistory:
        """Create quiz history record"""
        session = self.get_session()
        try:
            quiz = QuizHistory(
                id=str(uuid.uuid4()),
                student_register_number=quiz_data['student_register_number'],
                quiz_id=quiz_data['quiz_id'],
                subject=quiz_data['subject'],
                questions_count=quiz_data['questions_count'],
                correct_answers=quiz_data['correct_answers'],
                score=quiz_data['score'],
                time_taken=quiz_data['time_taken'],
                difficulty=quiz_data['difficulty'],
                questions=json.dumps(quiz_data['questions']),
                answers=json.dumps(quiz_data['answers']),
                correct_answers_list=json.dumps(quiz_data['correct_answers_list'])
            )
            session.add(quiz)
            session.commit()
            session.refresh(quiz)
            return quiz
        finally:
            session.close()
    
    def get_student_quiz_history(self, student_register_number: str) -> List[QuizHistory]:
        """Get quiz history for a student"""
        session = self.get_session()
        try:
            return session.query(QuizHistory).filter(
                QuizHistory.student_register_number == student_register_number
            ).order_by(QuizHistory.timestamp.desc()).all()
        finally:
            session.close()
    
    # Coding history operations
    def create_coding_history(self, coding_data: Dict[str, Any]) -> CodingHistory:
        """Create coding history record"""
        session = self.get_session()
        try:
            coding = CodingHistory(
                id=str(uuid.uuid4()),
                student_register_number=coding_data['student_register_number'],
                challenge_id=coding_data['challenge_id'],
                language=coding_data['language'],
                difficulty=coding_data['difficulty'],
                code=coding_data['code'],
                output=coding_data.get('output'),
                error=coding_data.get('error'),
                execution_time=coding_data.get('execution_time'),
                memory_usage=coding_data.get('memory_usage'),
                test_cases_passed=coding_data.get('test_cases_passed'),
                total_test_cases=coding_data.get('total_test_cases'),
                score=coding_data.get('score')
            )
            session.add(coding)
            session.commit()
            session.refresh(coding)
            return coding
        finally:
            session.close()
    
    def get_student_coding_history(self, student_register_number: str) -> List[CodingHistory]:
        """Get coding history for a student"""
        session = self.get_session()
        try:
            return session.query(CodingHistory).filter(
                CodingHistory.student_register_number == student_register_number
            ).order_by(CodingHistory.timestamp.desc()).all()
        finally:
            session.close()
    
    # Communication history operations
    def create_communication_history(self, comm_data: Dict[str, Any]) -> CommunicationHistory:
        """Create communication history record"""
        session = self.get_session()
        try:
            comm = CommunicationHistory(
                id=str(uuid.uuid4()),
                student_register_number=comm_data['student_register_number'],
                transcription=comm_data['transcription'],
                clarity=comm_data.get('clarity'),
                confidence=comm_data.get('confidence'),
                articulation=comm_data.get('articulation'),
                feedback=comm_data.get('feedback'),
                suggestions=comm_data.get('suggestions'),
                analysis=json.dumps(comm_data.get('analysis', {})),
                type=comm_data.get('type', 'communication_skills')
            )
            session.add(comm)
            session.commit()
            session.refresh(comm)
            return comm
        finally:
            session.close()
    
    def get_student_communication_history(self, student_register_number: str) -> List[CommunicationHistory]:
        """Get communication history for a student"""
        session = self.get_session()
        try:
            return session.query(CommunicationHistory).filter(
                CommunicationHistory.student_register_number == student_register_number
            ).order_by(CommunicationHistory.timestamp.desc()).all()
        finally:
            session.close()
    
    # Notification operations
    def create_notification(self, notification_data: Dict[str, Any]) -> Notification:
        """Create notification"""
        session = self.get_session()
        try:
            notification = Notification(
                id=str(uuid.uuid4()),
                user_id=notification_data['user_id'],
                title=notification_data['title'],
                message=notification_data['message'],
                type=notification_data['type']
            )
            session.add(notification)
            session.commit()
            session.refresh(notification)
            return notification
        finally:
            session.close()
    
    def get_user_notifications(self, user_id: str, unread_only: bool = False) -> List[Notification]:
        """Get notifications for a user"""
        session = self.get_session()
        try:
            query = session.query(Notification).filter(Notification.user_id == user_id)
            if unread_only:
                query = query.filter(Notification.is_read == False)
            return query.order_by(Notification.created_at.desc()).all()
        finally:
            session.close()
    
    def mark_notification_as_read(self, notification_id: str) -> bool:
        """Mark notification as read"""
        session = self.get_session()
        try:
            notification = session.query(Notification).filter(Notification.id == notification_id).first()
            if notification:
                notification.is_read = True
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    # Study log operations
    def create_study_log(self, log_data: Dict[str, Any]) -> StudyLog:
        """Create study log"""
        session = self.get_session()
        try:
            log = StudyLog(
                id=str(uuid.uuid4()),
                student_register_number=log_data['student_register_number'],
                activity_type=log_data['activity_type'],
                duration=log_data['duration'],
                subject=log_data.get('subject'),
                details=json.dumps(log_data.get('details', {}))
            )
            session.add(log)
            session.commit()
            session.refresh(log)
            return log
        finally:
            session.close()
    
    def get_student_study_logs(self, student_register_number: str) -> List[StudyLog]:
        """Get study logs for a student"""
        session = self.get_session()
        try:
            return session.query(StudyLog).filter(
                StudyLog.student_register_number == student_register_number
            ).order_by(StudyLog.timestamp.desc()).all()
        finally:
            session.close()
    
    # Student results aggregation
    def get_student_results(self, student_register_number: str) -> Dict[str, Any]:
        """Get aggregated results for a student"""
        session = self.get_session()
        try:
            # Get quiz results
            quiz_history = session.query(QuizHistory).filter(
                QuizHistory.student_register_number == student_register_number
            ).all()
            
            # Get coding results
            coding_history = session.query(CodingHistory).filter(
                CodingHistory.student_register_number == student_register_number
            ).all()
            
            # Get communication results
            comm_history = session.query(CommunicationHistory).filter(
                CommunicationHistory.student_register_number == student_register_number
            ).all()
            
            # Calculate averages
            quiz_scores = [q.score for q in quiz_history if q.score is not None]
            coding_scores = [c.score for c in coding_history if c.score is not None]
            comm_scores = []
            for c in comm_history:
                if c.clarity is not None and c.confidence is not None:
                    comm_scores.append((c.clarity + c.confidence) / 2)
            
            return {
                'student_register_number': student_register_number,
                'quiz_results': [
                    {
                        'id': q.id,
                        'subject': q.subject,
                        'score': q.score,
                        'difficulty': q.difficulty,
                        'timestamp': q.timestamp.isoformat()
                    } for q in quiz_history
                ],
                'coding_results': [
                    {
                        'id': c.id,
                        'language': c.language,
                        'score': c.score,
                        'difficulty': c.difficulty,
                        'timestamp': c.timestamp.isoformat()
                    } for c in coding_history
                ],
                'communication_results': [
                    {
                        'id': c.id,
                        'clarity': c.clarity,
                        'confidence': c.confidence,
                        'articulation': c.articulation,
                        'timestamp': c.timestamp.isoformat()
                    } for c in comm_history
                ],
                'quiz_average': sum(quiz_scores) / len(quiz_scores) if quiz_scores else None,
                'coding_average': sum(coding_scores) / len(coding_scores) if coding_scores else None,
                'communication_average': sum(comm_scores) / len(comm_scores) if comm_scores else None,
                'total_quizzes': len(quiz_history),
                'total_coding': len(coding_history),
                'total_communication': len(comm_history)
            }
        finally:
            session.close()

# Global database service instance
database_service = DatabaseService()
