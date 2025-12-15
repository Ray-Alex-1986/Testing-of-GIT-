"""
Pydantic schemas for request/response validation
"""
from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    role: str = "student"


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    preferences: Optional[Dict] = None


class UserResponse(UserBase):
    id: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


# Course Schemas
class CourseBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    difficulty_level: Optional[str] = "beginner"
    estimated_duration_hours: Optional[float] = None


class CourseCreate(CourseBase):
    instructor_id: int


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    difficulty_level: Optional[str] = None


class CourseResponse(CourseBase):
    id: int
    instructor_id: int
    created_at: datetime
    is_archived: bool
    ai_generated_summary: Optional[str] = None

    class Config:
        from_attributes = True


# Lesson Schemas
class LessonBase(BaseModel):
    title: str
    content: str
    lesson_type: str = "text"
    duration_minutes: Optional[int] = None


class LessonCreate(LessonBase):
    course_id: int
    order: int


class LessonUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    lesson_type: Optional[str] = None
    order: Optional[int] = None


class LessonResponse(LessonBase):
    id: int
    course_id: int
    order: int
    created_at: datetime
    is_archived: bool
    ai_summary: Optional[str] = None

    class Config:
        from_attributes = True


# Resource Schemas
class ResourceBase(BaseModel):
    title: str
    resource_type: str
    url: Optional[str] = None
    description: Optional[str] = None


class ResourceCreate(ResourceBase):
    lesson_id: int


class ResourceResponse(ResourceBase):
    id: int
    lesson_id: int
    created_at: datetime
    is_archived: bool

    class Config:
        from_attributes = True


# Enrollment Schemas
class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int


class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    enrolled_at: datetime
    progress_percentage: float
    is_active: bool

    class Config:
        from_attributes = True


# Progress Schemas
class ProgressCreate(BaseModel):
    student_id: int
    lesson_id: int
    completed: bool = False
    time_spent_minutes: int = 0
    notes: Optional[str] = None


class ProgressUpdate(BaseModel):
    completed: Optional[bool] = None
    time_spent_minutes: Optional[int] = None
    notes: Optional[str] = None


class ProgressResponse(BaseModel):
    id: int
    student_id: int
    lesson_id: int
    completed: bool
    completed_at: Optional[datetime] = None
    time_spent_minutes: int

    class Config:
        from_attributes = True


# Assessment Schemas
class QuestionSchema(BaseModel):
    id: int
    question: str
    type: str
    options: List[str]
    correct_answer: int
    explanation: str
    points: int


class AssessmentCreate(BaseModel):
    course_id: int
    title: str
    description: Optional[str] = None
    questions: List[Dict]
    total_points: int
    passing_score: int


class AssessmentResponse(BaseModel):
    id: int
    course_id: int
    title: str
    description: Optional[str] = None
    total_points: int
    passing_score: int
    created_at: datetime
    is_ai_generated: bool

    class Config:
        from_attributes = True


class AssessmentSubmissionCreate(BaseModel):
    assessment_id: int
    student_id: int
    answers: Dict


class AssessmentSubmissionResponse(BaseModel):
    id: int
    assessment_id: int
    student_id: int
    score: float
    submitted_at: datetime
    ai_feedback: Optional[str] = None

    class Config:
        from_attributes = True


# AI Recommendation Schemas
class RecommendationResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    recommendation_type: str
    reason: str
    confidence_score: float
    created_at: datetime

    class Config:
        from_attributes = True


# Archive Schemas
class ArchiveCreate(BaseModel):
    entity_type: str
    entity_id: int
    archived_by: int
    archive_reason: Optional[str] = None


class ArchiveResponse(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    archived_by: int
    archived_at: datetime
    archive_reason: Optional[str] = None
    restore_count: int

    class Config:
        from_attributes = True


# AI Service Schemas
class GenerateQuizRequest(BaseModel):
    lesson_content: str
    num_questions: int = Field(default=5, ge=1, le=20)


class PerformanceAnalysisResponse(BaseModel):
    average_score: float
    trend: str
    total_assessments: int
    prediction: str
    strengths: List[str]
    areas_for_improvement: List[str]


class SearchRequest(BaseModel):
    query: str
    entity_type: Optional[str] = None
