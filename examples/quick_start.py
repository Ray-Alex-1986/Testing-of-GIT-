"""
Quick start script to initialize the LMS with sample data
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lms.database import SessionLocal, init_db
from lms.models import User, Course, Lesson, Resource
from lms.auth import get_password_hash


def create_sample_data():
    """Create sample data for testing"""
    # Initialize database
    init_db()

    db = SessionLocal()

    try:
        # Check if data already exists
        if db.query(User).count() > 0:
            print("Sample data already exists!")
            return

        print("Creating sample data...")

        # Create users
        admin = User(
            username="admin",
            email="admin@lms.com",
            password_hash=get_password_hash("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        )

        instructor1 = User(
            username="prof_johnson",
            email="johnson@university.edu",
            password_hash=get_password_hash("teach123"),
            full_name="Dr. Sarah Johnson",
            role="instructor",
            is_active=True
        )

        instructor2 = User(
            username="prof_chen",
            email="chen@university.edu",
            password_hash=get_password_hash("teach123"),
            full_name="Prof. Michael Chen",
            role="instructor",
            is_active=True
        )

        student1 = User(
            username="alice_smith",
            email="alice@student.edu",
            password_hash=get_password_hash("student123"),
            full_name="Alice Smith",
            role="student",
            is_active=True
        )

        student2 = User(
            username="bob_jones",
            email="bob@student.edu",
            password_hash=get_password_hash("student123"),
            full_name="Bob Jones",
            role="student",
            is_active=True
        )

        db.add_all([admin, instructor1, instructor2, student1, student2])
        db.commit()

        print("✓ Created users")

        # Create courses
        course1 = Course(
            title="Introduction to Python Programming",
            description="Learn Python from scratch with hands-on examples and projects",
            instructor_id=instructor1.id,
            category="Programming",
            difficulty_level="beginner",
            estimated_duration_hours=40,
            is_archived=False
        )

        course2 = Course(
            title="Data Science Fundamentals",
            description="Master the fundamentals of data science including statistics, visualization, and machine learning",
            instructor_id=instructor1.id,
            category="Data Science",
            difficulty_level="intermediate",
            estimated_duration_hours=60,
            is_archived=False
        )

        course3 = Course(
            title="Web Development with FastAPI",
            description="Build modern web applications with FastAPI and Python",
            instructor_id=instructor2.id,
            category="Web Development",
            difficulty_level="intermediate",
            estimated_duration_hours=50,
            is_archived=False
        )

        db.add_all([course1, course2, course3])
        db.commit()

        print("✓ Created courses")

        # Create lessons for Python course
        python_lessons = [
            Lesson(
                course_id=course1.id,
                title="Getting Started with Python",
                content="Introduction to Python programming language, installation, and your first program",
                order=1,
                lesson_type="text",
                duration_minutes=45
            ),
            Lesson(
                course_id=course1.id,
                title="Variables and Data Types",
                content="Learn about Python variables, data types, and type conversion",
                order=2,
                lesson_type="text",
                duration_minutes=60
            ),
            Lesson(
                course_id=course1.id,
                title="Control Flow",
                content="Master if statements, loops, and conditional logic in Python",
                order=3,
                lesson_type="text",
                duration_minutes=75
            ),
            Lesson(
                course_id=course1.id,
                title="Functions and Modules",
                content="Create reusable code with functions and organize projects with modules",
                order=4,
                lesson_type="text",
                duration_minutes=90
            )
        ]

        # Create lessons for Data Science course
        ds_lessons = [
            Lesson(
                course_id=course2.id,
                title="Introduction to Data Science",
                content="Overview of data science, tools, and methodologies",
                order=1,
                lesson_type="text",
                duration_minutes=60
            ),
            Lesson(
                course_id=course2.id,
                title="NumPy for Numerical Computing",
                content="Learn NumPy for efficient numerical operations",
                order=2,
                lesson_type="text",
                duration_minutes=90
            ),
            Lesson(
                course_id=course2.id,
                title="Data Visualization with Matplotlib",
                content="Create stunning visualizations with Matplotlib and Seaborn",
                order=3,
                lesson_type="text",
                duration_minutes=120
            )
        ]

        # Create lessons for Web Development course
        web_lessons = [
            Lesson(
                course_id=course3.id,
                title="FastAPI Basics",
                content="Introduction to FastAPI framework and REST APIs",
                order=1,
                lesson_type="text",
                duration_minutes=60
            ),
            Lesson(
                course_id=course3.id,
                title="Database Integration",
                content="Connect FastAPI to databases using SQLAlchemy",
                order=2,
                lesson_type="text",
                duration_minutes=90
            )
        ]

        db.add_all(python_lessons + ds_lessons + web_lessons)
        db.commit()

        print("✓ Created lessons")

        # Create resources
        resources = [
            Resource(
                lesson_id=python_lessons[0].id,
                title="Python Official Documentation",
                resource_type="link",
                url="https://docs.python.org",
                description="Official Python documentation"
            ),
            Resource(
                lesson_id=python_lessons[1].id,
                title="Python Data Types Cheat Sheet",
                resource_type="pdf",
                url="https://example.com/cheatsheet.pdf",
                description="Quick reference for Python data types"
            )
        ]

        db.add_all(resources)
        db.commit()

        print("✓ Created resources")

        print("\n" + "=" * 60)
        print("Sample data created successfully!")
        print("=" * 60)
        print("\nLogin credentials:")
        print("-" * 60)
        print("Admin:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\nInstructors:")
        print("  Username: prof_johnson | Password: teach123")
        print("  Username: prof_chen     | Password: teach123")
        print("\nStudents:")
        print("  Username: alice_smith | Password: student123")
        print("  Username: bob_jones   | Password: student123")
        print("=" * 60)

    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_sample_data()
