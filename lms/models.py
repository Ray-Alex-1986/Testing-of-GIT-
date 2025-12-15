"""
Database models for AI-powered Learning Management System
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(String(20), nullable=False)  # student, instructor, admin
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    preferences = Column(JSON, default={})  # AI personalization data

    # Relationships
    enrolled_courses = relationship("Enrollment", back_populates="student")
    created_courses = relationship("Course", back_populates="instructor")
    progress = relationship("Progress", back_populates="student")
    assessments = relationship("AssessmentSubmission", back_populates="student")


class Course(Base):
    __tablename__ = 'courses'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    instructor_id = Column(Integer, ForeignKey('users.id'))
    category = Column(String(50))
    difficulty_level = Column(String(20))  # beginner, intermediate, advanced
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_archived = Column(Boolean, default=False)
    archived_at = Column(DateTime, nullable=True)
    thumbnail_url = Column(String(255))
    estimated_duration_hours = Column(Float)
    ai_generated_summary = Column(Text)  # AI-generated course summary

    # Relationships
    instructor = relationship("User", back_populates="created_courses")
    lessons = relationship("Lesson", back_populates="course", cascade="all, delete-orphan")
    enrollments = relationship("Enrollment", back_populates="course")


class Lesson(Base):
    __tablename__ = 'lessons'

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey('courses.id'))
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    order = Column(Integer, nullable=False)
    lesson_type = Column(String(20))  # video, text, quiz, interactive
    duration_minutes = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_archived = Column(Boolean, default=False)
    ai_summary = Column(Text)  # AI-generated lesson summary

    # Relationships
    course = relationship("Course", back_populates="lessons")
    progress = relationship("Progress", back_populates="lesson")
    resources = relationship("Resource", back_populates="lesson", cascade="all, delete-orphan")


class Resource(Base):
    __tablename__ = 'resources'

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey('lessons.id'))
    title = Column(String(200), nullable=False)
    resource_type = Column(String(50))  # pdf, video, link, document
    url = Column(String(500))
    file_path = Column(String(500))  # For archived local files
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_archived = Column(Boolean, default=False)

    # Relationships
    lesson = relationship("Lesson", back_populates="resources")


class Enrollment(Base):
    __tablename__ = 'enrollments'

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    course_id = Column(Integer, ForeignKey('courses.id'))
    enrolled_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    progress_percentage = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)

    # Relationships
    student = relationship("User", back_populates="enrolled_courses")
    course = relationship("Course", back_populates="enrollments")


class Progress(Base):
    __tablename__ = 'progress'

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    lesson_id = Column(Integer, ForeignKey('lessons.id'))
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    time_spent_minutes = Column(Integer, default=0)
    notes = Column(Text)

    # Relationships
    student = relationship("User", back_populates="progress")
    lesson = relationship("Lesson", back_populates="progress")


class Assessment(Base):
    __tablename__ = 'assessments'

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey('courses.id'))
    title = Column(String(200), nullable=False)
    description = Column(Text)
    questions = Column(JSON)  # Store questions in JSON format
    total_points = Column(Integer)
    passing_score = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_ai_generated = Column(Boolean, default=False)

    # Relationships
    submissions = relationship("AssessmentSubmission", back_populates="assessment")


class AssessmentSubmission(Base):
    __tablename__ = 'assessment_submissions'

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey('assessments.id'))
    student_id = Column(Integer, ForeignKey('users.id'))
    answers = Column(JSON)  # Student's answers in JSON format
    score = Column(Float)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    ai_feedback = Column(Text)  # AI-generated feedback

    # Relationships
    assessment = relationship("Assessment", back_populates="submissions")
    student = relationship("User", back_populates="assessments")


class AIRecommendation(Base):
    __tablename__ = 'ai_recommendations'

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    course_id = Column(Integer, ForeignKey('courses.id'))
    recommendation_type = Column(String(50))  # next_course, review_lesson, practice_topic
    reason = Column(Text)
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_dismissed = Column(Boolean, default=False)


class Archive(Base):
    __tablename__ = 'archives'

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(50))  # course, lesson, resource
    entity_id = Column(Integer)
    archived_data = Column(JSON)  # Complete snapshot of archived entity
    archived_by = Column(Integer, ForeignKey('users.id'))
    archived_at = Column(DateTime, default=datetime.utcnow)
    archive_reason = Column(Text)
    restore_count = Column(Integer, default=0)

    # For full-text search on archived content
    searchable_content = Column(Text)
