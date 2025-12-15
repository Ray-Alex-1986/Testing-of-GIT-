# AI-Powered Learning Management and Archiving System

A comprehensive, AI-enhanced Learning Management System (LMS) with advanced archiving capabilities, built with FastAPI, SQLAlchemy, and modern AI integration.

## Features

### Core LMS Functionality
- **User Management**: Support for students, instructors, and administrators
- **Course Management**: Create, update, and organize courses with metadata
- **Lesson Management**: Structured lessons with multiple content types (video, text, interactive)
- **Resource Management**: Attach files, links, and materials to lessons
- **Enrollment System**: Student enrollment and course access control
- **Progress Tracking**: Monitor student progress through courses and lessons

### AI-Powered Features
- **Intelligent Recommendations**: Personalized course recommendations based on learning patterns
- **Content Summarization**: AI-generated summaries for courses and lessons
- **Automated Quiz Generation**: Generate assessments from lesson content
- **Performance Analytics**: AI-driven analysis of student performance with predictions
- **Automated Feedback**: Intelligent feedback on assessments
- **Learning Style Detection**: Identify student learning preferences
- **Semantic Search**: Advanced search across course content

### Archiving System
- **Complete Content Archiving**: Archive courses, lessons, and resources
- **Version Control**: Maintain historical snapshots of content
- **Full-Text Search**: Search through archived content
- **Easy Restoration**: Restore archived content when needed
- **Export Capabilities**: Export archives to JSON files
- **Archive Analytics**: Statistics and insights on archived content

## Architecture

```
lms/
├── models.py           # SQLAlchemy database models
├── schemas.py          # Pydantic validation schemas
├── database.py         # Database configuration
├── main.py            # FastAPI application and endpoints
├── ai_service.py      # AI integration layer
├── archive_service.py # Archiving functionality
└── auth.py            # Authentication utilities
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd Testing-of-GIT-
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Initialize the database:
```bash
python -c "from lms.database import init_db; init_db()"
```

4. Run the application:
```bash
cd lms
python main.py
```

Or using uvicorn:
```bash
uvicorn lms.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, access the interactive API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### User Management
- `POST /users/` - Create a new user
- `GET /users/{user_id}` - Get user by ID
- `GET /users/` - List all users
- `PATCH /users/{user_id}` - Update user information

### Course Management
- `POST /courses/` - Create a new course
- `GET /courses/{course_id}` - Get course by ID
- `GET /courses/` - List all courses
- `PATCH /courses/{course_id}` - Update course
- `DELETE /courses/{course_id}` - Delete course

### Lesson Management
- `POST /lessons/` - Create a new lesson
- `GET /lessons/{lesson_id}` - Get lesson by ID
- `GET /courses/{course_id}/lessons` - List course lessons
- `PATCH /lessons/{lesson_id}` - Update lesson

### Enrollment
- `POST /enrollments/` - Enroll student in course
- `GET /students/{student_id}/enrollments` - Get student enrollments

### Progress Tracking
- `POST /progress/` - Create/update progress record
- `GET /students/{student_id}/progress` - Get student progress

### AI-Powered Endpoints
- `POST /ai/generate-quiz` - Generate AI quiz from content
- `GET /ai/recommendations/{student_id}` - Get personalized recommendations
- `GET /ai/performance/{student_id}` - Get performance analysis

### Archive Management
- `POST /archives/course/{course_id}` - Archive a course
- `POST /archives/lesson/{lesson_id}` - Archive a lesson
- `POST /archives/search` - Search archived content
- `POST /archives/{archive_id}/restore` - Restore from archive
- `GET /archives/statistics` - Get archive statistics

## Usage Examples

### Creating a User
```bash
curl -X POST "http://localhost:8000/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword",
    "full_name": "John Doe",
    "role": "student"
  }'
```

### Creating a Course
```bash
curl -X POST "http://localhost:8000/courses/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Introduction to Python",
    "description": "Learn Python programming from scratch",
    "instructor_id": 1,
    "category": "programming",
    "difficulty_level": "beginner",
    "estimated_duration_hours": 40
  }'
```

### Generating AI Quiz
```bash
curl -X POST "http://localhost:8000/ai/generate-quiz" \
  -H "Content-Type: application/json" \
  -d '{
    "lesson_content": "Python is a high-level programming language...",
    "num_questions": 5
  }'
```

### Archiving a Course
```bash
curl -X POST "http://localhost:8000/archives/course/1?archived_by=1&reason=Course%20outdated"
```

## Database Schema

### Main Tables
- **users**: User accounts (students, instructors, admins)
- **courses**: Course information
- **lessons**: Lesson content within courses
- **resources**: Learning resources attached to lessons
- **enrollments**: Student course enrollments
- **progress**: Student learning progress
- **assessments**: Quizzes and tests
- **assessment_submissions**: Student assessment submissions
- **ai_recommendations**: AI-generated recommendations
- **archives**: Archived content snapshots

## AI Service Capabilities

The AI service provides:

1. **Content Analysis**
   - Automatic summarization of courses and lessons
   - Key topic extraction

2. **Assessment Generation**
   - Quiz generation from lesson content
   - Customizable question count and difficulty

3. **Personalization**
   - Learning path recommendations
   - Content suggestions based on performance
   - Learning style detection

4. **Analytics**
   - Performance trend analysis
   - Strength and weakness identification
   - Predictive insights

5. **Search**
   - Semantic search across content
   - Context-aware results

## Archiving System

### Archive Features
- Complete snapshots of archived entities
- Searchable metadata
- Easy restoration
- File export for backup
- Archive statistics and reporting

### Archive Workflow
1. Archive content (course/lesson)
2. Complete snapshot created
3. Original marked as archived
4. Searchable in archive index
5. Can be restored anytime

## Configuration

### Environment Variables
- `DATABASE_URL`: Database connection string (default: sqlite:///./lms_database.db)
- `SECRET_KEY`: JWT secret key for authentication
- `ARCHIVE_DIRECTORY`: Directory for archive files (default: ./archives)

### Security
- Password hashing with bcrypt
- JWT token-based authentication
- CORS middleware enabled
- Input validation with Pydantic

## Development

### Project Structure
```
Testing-of-GIT-/
├── lms/                    # Main application package
│   ├── __init__.py
│   ├── main.py            # FastAPI app
│   ├── models.py          # Database models
│   ├── schemas.py         # Pydantic schemas
│   ├── database.py        # DB configuration
│   ├── ai_service.py      # AI features
│   ├── archive_service.py # Archiving
│   └── auth.py            # Authentication
├── archives/              # Archived content (created at runtime)
├── requirements.txt       # Python dependencies
├── setup.py              # Package setup
└── README.md             # This file
```

### Testing
Run tests with pytest:
```bash
pytest tests/
```

### Code Quality
- Type hints throughout codebase
- Comprehensive docstrings
- PEP 8 compliant
- Modular architecture

## Future Enhancements

- [ ] Integration with external AI APIs (OpenAI, Anthropic)
- [ ] Real-time collaboration features
- [ ] Advanced analytics dashboard
- [ ] Video streaming support
- [ ] Mobile app integration
- [ ] Gamification elements
- [ ] Social learning features
- [ ] Advanced reporting tools
- [ ] Multi-language support
- [ ] Offline mode capabilities

## Contributing

Contributions are welcome! Please follow these steps:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Contact the development team
- Check the documentation

## Authors

LMS Development Team

## Acknowledgments

- FastAPI for the excellent web framework
- SQLAlchemy for robust ORM
- The open-source community

---

Built with ❤️ for better learning experiences
