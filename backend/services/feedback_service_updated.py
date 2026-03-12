# Updated Feedback service using SQLite instead of JSON files
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from models.feedback_models import (
    FeedbackInput, FeedbackOutput, GetStudentFeedbackInput,
    GetStudentResultsInput, StudentResultsOutput, FeedbackType,
    GetStudentScoreInput, StudentScoreOutput,
)
from services.database_service import database_service

class ResultType:
    QUIZ = "quiz"
    CODING = "coding"
    COMMUNICATION = "communication"

class FeedbackServiceUpdated:
    def __init__(self):
        # Using database service instead of JSON files
        pass
    
    def add_feedback(self, feedback_input: FeedbackInput) -> FeedbackOutput:
        """Add new feedback using database"""
        feedback_data = feedback_input.dict()
        
        # Create feedback in database
        feedback = database_service.create_feedback(feedback_data)
        
        # Convert to output format
        return FeedbackOutput(
            feedback_id=feedback.feedback_id,
            student_register_number=feedback.student_register_number,
            teacher_id=feedback.teacher_id,
            feedback_text=feedback.feedback_text,
            feedback_type=feedback.feedback_type,
            score=feedback.score,
            subject=feedback.subject,
            related_id=feedback.related_id,
            created_at=feedback.created_at,
            is_read=feedback.is_read,
            teacher_name=feedback.teacher_name
        )
    
    def get_student_feedback(self, input_data: GetStudentFeedbackInput) -> List[FeedbackOutput]:
        """Get feedback for a student using database"""
        feedback_list = database_service.get_student_feedback(
            input_data.student_register_number,
            input_data.feedback_type.value if input_data.feedback_type else None
        )
        
        return [
            FeedbackOutput(
                feedback_id=f.feedback_id,
                student_register_number=f.student_register_number,
                teacher_id=f.teacher_id,
                feedback_text=f.feedback_text,
                feedback_type=f.feedback_type,
                score=f.score,
                subject=f.subject,
                related_id=f.related_id,
                created_at=f.created_at,
                is_read=f.is_read,
                teacher_name=f.teacher_name
            ) for f in feedback_list
        ]
    
    def mark_feedback_as_read(self, feedback_id: str) -> bool:
        """Mark feedback as read using database"""
        return database_service.mark_feedback_as_read(feedback_id)
    
    def get_student_results(self, input_data: GetStudentResultsInput) -> StudentResultsOutput:
        """Get student results using database"""
        results = database_service.get_student_results(input_data.student_register_number)
        
        # Filter by result type if specified
        if input_data.result_type and input_data.result_type != "all":
            if input_data.result_type == "quiz":
                results['coding_results'] = []
                results['communication_results'] = []
            elif input_data.result_type == "coding":
                results['quiz_results'] = []
                results['communication_results'] = []
            elif input_data.result_type == "communication":
                results['quiz_results'] = []
                results['coding_results'] = []
        
        return StudentResultsOutput(
            student_register_number=results['student_register_number'],
            quiz_results=results['quiz_results'],
            coding_results=results['coding_results'],
            communication_results=results['communication_results'],
            quiz_average=results['quiz_average'],
            coding_average=results['coding_average'],
            communication_average=results['communication_average'],
            total_quizzes=results['total_quizzes'],
            total_coding=results['total_coding'],
            total_communication=results['total_communication']
        )
    
    def get_student_score(self, input_data: GetStudentScoreInput) -> StudentScoreOutput:
        """Legacy method - get student quiz scores"""
        results = database_service.get_student_results(input_data.student_register_number)
        
        return StudentScoreOutput(
            student_register_number=results['student_register_number'],
            quiz_scores=results['quiz_results'],
            average_score=results['quiz_average'] or 0,
            total_quizzes=results['total_quizzes']
        )
    
    def add_quiz_result(self, quiz_data: Dict[str, Any]) -> str:
        """Add quiz result using database"""
        quiz = database_service.create_quiz_history(quiz_data)
        return quiz.id
    
    def add_coding_result(self, coding_data: Dict[str, Any]) -> str:
        """Add coding result using database"""
        coding = database_service.create_coding_history(coding_data)
        return coding.id
    
    def add_communication_result(self, comm_data: Dict[str, Any]) -> str:
        """Add communication result using database"""
        comm = database_service.create_communication_history(comm_data)
        return comm.id
    
    def get_quiz_history(self, student_register_number: str) -> List[Dict[str, Any]]:
        """Get quiz history using database"""
        quiz_history = database_service.get_student_quiz_history(student_register_number)
        
        return [
            {
                'id': q.id,
                'student_register_number': q.student_register_number,
                'quiz_id': q.quiz_id,
                'subject': q.subject,
                'questions_count': q.questions_count,
                'correct_answers': q.correct_answers,
                'score': q.score,
                'time_taken': q.time_taken,
                'difficulty': q.difficulty,
                'questions': json.loads(q.questions),
                'answers': json.loads(q.answers),
                'correct_answers_list': json.loads(q.correct_answers_list),
                'timestamp': q.timestamp.isoformat()
            } for q in quiz_history
        ]
    
    def get_coding_history(self, student_register_number: str) -> List[Dict[str, Any]]:
        """Get coding history using database"""
        coding_history = database_service.get_student_coding_history(student_register_number)
        
        return [
            {
                'id': c.id,
                'student_register_number': c.student_register_number,
                'challenge_id': c.challenge_id,
                'language': c.language,
                'difficulty': c.difficulty,
                'code': c.code,
                'output': c.output,
                'error': c.error,
                'execution_time': c.execution_time,
                'memory_usage': c.memory_usage,
                'test_cases_passed': c.test_cases_passed,
                'total_test_cases': c.total_test_cases,
                'score': c.score,
                'timestamp': c.timestamp.isoformat()
            } for c in coding_history
        ]
    
    def get_communication_history(self, student_register_number: str) -> List[Dict[str, Any]]:
        """Get communication history using database"""
        comm_history = database_service.get_student_communication_history(student_register_number)
        
        return [
            {
                'id': c.id,
                'student_register_number': c.student_register_number,
                'transcription': c.transcription,
                'clarity': c.clarity,
                'confidence': c.confidence,
                'articulation': c.articulation,
                'feedback': c.feedback,
                'suggestions': c.suggestions,
                'analysis': json.loads(c.analysis) if c.analysis else {},
                'timestamp': c.timestamp.isoformat(),
                'type': c.type
            } for c in comm_history
        ]
