# SQLite Database Setup for Study Buddy

This guide explains how to set up and use the SQLite database for the Study Buddy application.

## Files Added

### 1. Database Models (`models/database_models.py`)
- SQLAlchemy ORM models for all entities
- Includes: User, Feedback, QuizHistory, CodingHistory, CommunicationHistory, Notification, StudyLog
- Database connection and session management

### 2. Database Service (`services/database_service.py`)
- CRUD operations for all database models
- High-level methods for common operations
- Data aggregation and analysis methods

### 3. Database Initialization (`database/init_db.py`)
- Creates SQLite database and all tables
- Sets up indexes for performance
- Uses raw SQL for initial setup

### 4. Updated Feedback Service (`services/feedback_service_updated.py`)
- SQLite-based version of the feedback service
- Replaces JSON file operations with database operations
- Maintains same API interface

### 5. Migration Script (`scripts/migrate_data.py`)
- Migrates existing JSON data to SQLite database
- Preserves all existing data
- Handles data type conversions

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
cd backend
python database/init_db.py
```

### 3. Migrate Existing Data (Optional)
```bash
python scripts/migrate_data.py
```

## Database Schema

### Users Table
- `id` (Primary Key)
- `username` (Unique)
- `email` (Unique)
- `password_hash`
- `role` (student/teacher/admin)
- `register_number` (Unique)
- `full_name`
- `created_at`, `updated_at`

### Feedback Table
- `feedback_id` (Primary Key)
- `student_register_number` (Foreign Key)
- `teacher_id` (Foreign Key)
- `feedback_text`
- `feedback_type` (quiz/coding/communication/general)
- `score` (0-100)
- `subject`
- `related_id`
- `created_at`
- `is_read`
- `teacher_name`

### Quiz History Table
- `id` (Primary Key)
- `student_register_number` (Foreign Key)
- `quiz_id`
- `subject`
- `questions_count`
- `correct_answers`
- `score` (0-100)
- `time_taken`
- `difficulty` (easy/medium/hard)
- `questions` (JSON)
- `answers` (JSON)
- `correct_answers_list` (JSON)
- `timestamp`

### Coding History Table
- `id` (Primary Key)
- `student_register_number` (Foreign Key)
- `challenge_id`
- `language`
- `difficulty` (easy/medium/hard)
- `code`
- `output`
- `error`
- `execution_time`
- `memory_usage`
- `test_cases_passed`
- `total_test_cases`
- `score` (0-100)
- `timestamp`

### Communication History Table
- `id` (Primary Key)
- `student_register_number` (Foreign Key)
- `transcription`
- `clarity` (0-100)
- `confidence` (0-100)
- `articulation` (0-100)
- `feedback`
- `suggestions`
- `analysis` (JSON)
- `timestamp`
- `type`

### Notifications Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `title`
- `message`
- `type` (feedback/quiz_result/coding_result/communication_result/system)
- `is_read`
- `created_at`

### Study Logs Table
- `id` (Primary Key)
- `student_register_number` (Foreign Key)
- `activity_type` (quiz/coding/communication/study)
- `duration` (minutes)
- `subject`
- `details` (JSON)
- `timestamp`

## Usage Examples

### Using the Database Service
```python
from services.database_service import database_service

# Create feedback
feedback = database_service.create_feedback({
    'student_register_number': 'RA2432242010021',
    'teacher_id': 'teacher123',
    'feedback_text': 'Great work!',
    'feedback_type': 'quiz',
    'score': 85
})

# Get student feedback
feedback_list = database_service.get_student_feedback('RA2432242010021')

# Get student results
results = database_service.get_student_results('RA2432242010021')
```

### Using the Updated Feedback Service
```python
from services.feedback_service_updated import FeedbackServiceUpdated
from models.feedback_models import FeedbackInput, FeedbackType

feedback_service = FeedbackServiceUpdated()

# Add feedback
feedback_input = FeedbackInput(
    student_register_number='RA2432242010021',
    teacher_id='teacher123',
    feedback_text='Great work!',
    feedback_type=FeedbackType.QUIZ,
    score=85
)

feedback_output = feedback_service.add_feedback(feedback_input)
```

## Benefits of SQLite

1. **Performance**: Faster queries with proper indexing
2. **Data Integrity**: Foreign key constraints and data validation
3. **Scalability**: Better handling of large datasets
4. **Concurrency**: Multiple read operations
5. **Transactions**: ACID compliance for data consistency
6. **Maintenance**: Easier backups and data management

## Migration from JSON

The migration script automatically:
- Creates all database tables
- Migrates users, feedback, quiz history, coding history, communication history, notifications, and study logs
- Preserves all existing data
- Handles data type conversions
- Provides progress feedback

## Next Steps

1. Update existing API endpoints to use the new database service
2. Replace JSON file operations with database operations in all services
3. Add proper error handling for database operations
4. Implement database connection pooling for better performance
5. Add database backup and maintenance procedures
