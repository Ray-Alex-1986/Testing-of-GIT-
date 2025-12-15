"""
Main FastAPI application for AI-powered Learning Management System
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta

from database import get_db, init_db
from models import (
    User, Course, Lesson, Resource, Enrollment, Progress,
    Assessment, AssessmentSubmission, AIRecommendation
)
from schemas import (
    UserCreate, UserResponse, UserUpdate,
    CourseCreate, CourseResponse, CourseUpdate,
    LessonCreate, LessonResponse, LessonUpdate,
    ResourceCreate, ResourceResponse,
    EnrollmentCreate, EnrollmentResponse,
    ProgressCreate, ProgressResponse, ProgressUpdate,
    AssessmentCreate, AssessmentResponse,
    AssessmentSubmissionCreate, AssessmentSubmissionResponse,
    RecommendationResponse, ArchiveCreate, ArchiveResponse,
    GenerateQuizRequest, PerformanceAnalysisResponse, SearchRequest
)
from auth import get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from ai_service import AIService
from archive_service import ArchiveService

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Learning Management System",
    description="Comprehensive LMS with AI capabilities and archiving",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ai_service = AIService()
archive_service = ArchiveService()


@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()


@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": "Welcome to AI-Powered Learning Management System",
        "version": "1.0.0",
        "features": [
            "Course Management",
            "AI-Powered Recommendations",
            "Intelligent Assessments",
            "Content Archiving",
            "Progress Tracking",
            "Performance Analytics"
        ]
    }


# ==================== User Endpoints ====================

@app.post("/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    # Check if user already exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/users/", response_model=List[UserResponse])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all users"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@app.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update user information"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    for field, value in user_update.dict(exclude_unset=True).items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user


# ==================== Course Endpoints ====================

@app.post("/courses/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    """Create a new course"""
    db_course = Course(**course.dict())
    db.add(db_course)
    db.commit()
    db.refresh(db_course)

    # Generate AI summary
    lessons = db.query(Lesson).filter(Lesson.course_id == db_course.id).all()
    lesson_data = [{"title": l.title, "content": l.content} for l in lessons]
    summary = ai_service.generate_course_summary(
        db_course.title, db_course.description or "", lesson_data
    )
    db_course.ai_generated_summary = summary
    db.commit()

    return db_course


@app.get("/courses/{course_id}", response_model=CourseResponse)
def get_course(course_id: int, db: Session = Depends(get_db)):
    """Get course by ID"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@app.get("/courses/", response_model=List[CourseResponse])
def list_courses(
    skip: int = 0,
    limit: int = 100,
    include_archived: bool = False,
    db: Session = Depends(get_db)
):
    """List all courses"""
    query = db.query(Course)
    if not include_archived:
        query = query.filter(Course.is_archived == False)
    courses = query.offset(skip).limit(limit).all()
    return courses


@app.patch("/courses/{course_id}", response_model=CourseResponse)
def update_course(course_id: int, course_update: CourseUpdate, db: Session = Depends(get_db)):
    """Update course information"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    for field, value in course_update.dict(exclude_unset=True).items():
        setattr(course, field, value)

    db.commit()
    db.refresh(course)
    return course


@app.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(course_id: int, db: Session = Depends(get_db)):
    """Delete a course"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    db.delete(course)
    db.commit()
    return None


# ==================== Lesson Endpoints ====================

@app.post("/lessons/", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
def create_lesson(lesson: LessonCreate, db: Session = Depends(get_db)):
    """Create a new lesson"""
    db_lesson = Lesson(**lesson.dict())
    db.add(db_lesson)
    db.commit()
    db.refresh(db_lesson)

    # Generate AI summary
    summary = ai_service.generate_lesson_summary(db_lesson.title, db_lesson.content)
    db_lesson.ai_summary = summary
    db.commit()

    return db_lesson


@app.get("/lessons/{lesson_id}", response_model=LessonResponse)
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    """Get lesson by ID"""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@app.get("/courses/{course_id}/lessons", response_model=List[LessonResponse])
def list_course_lessons(course_id: int, db: Session = Depends(get_db)):
    """List all lessons for a course"""
    lessons = db.query(Lesson).filter(Lesson.course_id == course_id).order_by(Lesson.order).all()
    return lessons


@app.patch("/lessons/{lesson_id}", response_model=LessonResponse)
def update_lesson(lesson_id: int, lesson_update: LessonUpdate, db: Session = Depends(get_db)):
    """Update lesson information"""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    for field, value in lesson_update.dict(exclude_unset=True).items():
        setattr(lesson, field, value)

    db.commit()
    db.refresh(lesson)
    return lesson


# ==================== Enrollment Endpoints ====================

@app.post("/enrollments/", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def enroll_student(enrollment: EnrollmentCreate, db: Session = Depends(get_db)):
    """Enroll a student in a course"""
    # Check if already enrolled
    existing = db.query(Enrollment).filter(
        Enrollment.student_id == enrollment.student_id,
        Enrollment.course_id == enrollment.course_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Student already enrolled")

    db_enrollment = Enrollment(**enrollment.dict())
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment


@app.get("/students/{student_id}/enrollments", response_model=List[EnrollmentResponse])
def get_student_enrollments(student_id: int, db: Session = Depends(get_db)):
    """Get all enrollments for a student"""
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == student_id).all()
    return enrollments


# ==================== Progress Tracking Endpoints ====================

@app.post("/progress/", response_model=ProgressResponse, status_code=status.HTTP_201_CREATED)
def create_progress(progress: ProgressCreate, db: Session = Depends(get_db)):
    """Create or update progress record"""
    existing = db.query(Progress).filter(
        Progress.student_id == progress.student_id,
        Progress.lesson_id == progress.lesson_id
    ).first()

    if existing:
        for field, value in progress.dict().items():
            setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing

    db_progress = Progress(**progress.dict())
    db.add(db_progress)
    db.commit()
    db.refresh(db_progress)
    return db_progress


@app.get("/students/{student_id}/progress", response_model=List[ProgressResponse])
def get_student_progress(student_id: int, db: Session = Depends(get_db)):
    """Get all progress for a student"""
    progress = db.query(Progress).filter(Progress.student_id == student_id).all()
    return progress


# ==================== AI-Powered Endpoints ====================

@app.post("/ai/generate-quiz")
def generate_quiz(request: GenerateQuizRequest):
    """Generate AI-powered quiz from lesson content"""
    questions = ai_service.generate_quiz(request.lesson_content, request.num_questions)
    return {"questions": questions}


@app.get("/ai/recommendations/{student_id}")
def get_recommendations(student_id: int, db: Session = Depends(get_db)):
    """Get personalized AI recommendations for a student"""
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == student_id).all()
    completed_courses = [
        {"id": e.course_id, "category": e.course.category}
        for e in enrollments if e.completed_at is not None
    ]

    progress = db.query(Progress).filter(Progress.student_id == student_id).all()
    progress_data = {
        "average_score": 75.0,  # Calculate from actual data
        "completion_rate": len([p for p in progress if p.completed]) / len(progress) if progress else 0
    }

    recommendations = ai_service.get_personalized_recommendations(
        student_id, completed_courses, progress_data
    )

    return {"recommendations": recommendations}


@app.get("/ai/performance/{student_id}", response_model=PerformanceAnalysisResponse)
def analyze_performance(student_id: int, db: Session = Depends(get_db)):
    """Get AI-powered performance analysis for a student"""
    submissions = db.query(AssessmentSubmission).filter(
        AssessmentSubmission.student_id == student_id
    ).all()

    assessment_history = [
        {"score": s.score, "date": s.submitted_at}
        for s in submissions
    ]

    analysis = ai_service.analyze_student_performance(assessment_history)
    return analysis


# ==================== Archive Endpoints ====================

@app.post("/archives/course/{course_id}", response_model=ArchiveResponse)
def archive_course(course_id: int, archived_by: int, reason: str = "", db: Session = Depends(get_db)):
    """Archive a course"""
    try:
        archive = archive_service.archive_course(db, course_id, archived_by, reason)
        return archive
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/archives/lesson/{lesson_id}", response_model=ArchiveResponse)
def archive_lesson(lesson_id: int, archived_by: int, reason: str = "", db: Session = Depends(get_db)):
    """Archive a lesson"""
    try:
        archive = archive_service.archive_lesson(db, lesson_id, archived_by, reason)
        return archive
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/archives/search")
def search_archives(request: SearchRequest, db: Session = Depends(get_db)):
    """Search through archived content"""
    results = archive_service.search_archives(db, request.query, request.entity_type)
    return {"results": results, "count": len(results)}


@app.post("/archives/{archive_id}/restore")
def restore_archive(archive_id: int, db: Session = Depends(get_db)):
    """Restore content from archive"""
    try:
        restored = archive_service.restore_course(db, archive_id)
        return {"message": "Content restored successfully", "id": restored.id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/archives/statistics")
def get_archive_statistics(db: Session = Depends(get_db)):
    """Get archive statistics"""
    stats = archive_service.get_archive_statistics(db)
    return stats


# ==================== Health Check ====================

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AI-LMS"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
