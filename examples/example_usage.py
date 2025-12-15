"""
Example usage of the AI-Powered Learning Management System
This script demonstrates common operations and workflows
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def create_user(username, email, password, role="student"):
    """Create a new user"""
    response = requests.post(
        f"{BASE_URL}/users/",
        json={
            "username": username,
            "email": email,
            "password": password,
            "full_name": username.replace("_", " ").title(),
            "role": role
        }
    )
    return response.json()


def create_course(title, description, instructor_id, category="general"):
    """Create a new course"""
    response = requests.post(
        f"{BASE_URL}/courses/",
        json={
            "title": title,
            "description": description,
            "instructor_id": instructor_id,
            "category": category,
            "difficulty_level": "beginner",
            "estimated_duration_hours": 20
        }
    )
    return response.json()


def create_lesson(course_id, title, content, order):
    """Create a new lesson"""
    response = requests.post(
        f"{BASE_URL}/lessons/",
        json={
            "course_id": course_id,
            "title": title,
            "content": content,
            "order": order,
            "lesson_type": "text",
            "duration_minutes": 30
        }
    )
    return response.json()


def enroll_student(student_id, course_id):
    """Enroll a student in a course"""
    response = requests.post(
        f"{BASE_URL}/enrollments/",
        json={
            "student_id": student_id,
            "course_id": course_id
        }
    )
    return response.json()


def track_progress(student_id, lesson_id, completed=True, time_spent=30):
    """Track student progress on a lesson"""
    response = requests.post(
        f"{BASE_URL}/progress/",
        json={
            "student_id": student_id,
            "lesson_id": lesson_id,
            "completed": completed,
            "time_spent_minutes": time_spent,
            "notes": "Great lesson!"
        }
    )
    return response.json()


def generate_quiz(lesson_content, num_questions=5):
    """Generate AI quiz from lesson content"""
    response = requests.post(
        f"{BASE_URL}/ai/generate-quiz",
        json={
            "lesson_content": lesson_content,
            "num_questions": num_questions
        }
    )
    return response.json()


def get_recommendations(student_id):
    """Get AI recommendations for a student"""
    response = requests.get(f"{BASE_URL}/ai/recommendations/{student_id}")
    return response.json()


def get_performance_analysis(student_id):
    """Get AI performance analysis"""
    response = requests.get(f"{BASE_URL}/ai/performance/{student_id}")
    return response.json()


def archive_course(course_id, archived_by, reason=""):
    """Archive a course"""
    response = requests.post(
        f"{BASE_URL}/archives/course/{course_id}",
        params={"archived_by": archived_by, "reason": reason}
    )
    return response.json()


def search_archives(query, entity_type=None):
    """Search through archives"""
    response = requests.post(
        f"{BASE_URL}/archives/search",
        json={"query": query, "entity_type": entity_type}
    )
    return response.json()


def main():
    """Demonstrate complete workflow"""
    print("=" * 50)
    print("AI-LMS Example Workflow")
    print("=" * 50)

    # 1. Create users
    print("\n1. Creating users...")
    instructor = create_user("prof_smith", "smith@university.edu", "pass123", "instructor")
    student = create_user("alice_johnson", "alice@student.edu", "pass456", "student")
    print(f"   Created instructor: {instructor['username']} (ID: {instructor['id']})")
    print(f"   Created student: {student['username']} (ID: {student['id']})")

    # 2. Create a course
    print("\n2. Creating course...")
    course = create_course(
        "Introduction to Python Programming",
        "Learn Python from basics to advanced concepts",
        instructor['id'],
        "programming"
    )
    print(f"   Created course: {course['title']} (ID: {course['id']})")

    # 3. Create lessons
    print("\n3. Creating lessons...")
    lessons = [
        create_lesson(
            course['id'],
            "Python Basics - Variables and Data Types",
            "In this lesson, we'll cover Python variables, data types including integers, floats, strings, and booleans. You'll learn how to declare variables and work with different data types.",
            1
        ),
        create_lesson(
            course['id'],
            "Control Flow - If Statements and Loops",
            "Learn about conditional statements (if, elif, else) and loops (for, while) in Python. Understanding control flow is essential for writing dynamic programs.",
            2
        ),
        create_lesson(
            course['id'],
            "Functions and Modules",
            "Discover how to create reusable code with functions and organize your code using modules. We'll cover function parameters, return values, and importing modules.",
            3
        )
    ]
    print(f"   Created {len(lessons)} lessons")

    # 4. Enroll student
    print("\n4. Enrolling student...")
    enrollment = enroll_student(student['id'], course['id'])
    print(f"   Enrolled {student['username']} in {course['title']}")

    # 5. Track progress
    print("\n5. Tracking student progress...")
    for i, lesson in enumerate(lessons[:2]):  # Complete first 2 lessons
        progress = track_progress(student['id'], lesson['id'], True, 30)
        print(f"   Completed: {lesson['title']}")

    # 6. Generate AI quiz
    print("\n6. Generating AI quiz...")
    quiz = generate_quiz(lessons[0]['content'], 3)
    print(f"   Generated {len(quiz['questions'])} questions")
    for q in quiz['questions']:
        print(f"   - {q['question']}")

    # 7. Get AI recommendations
    print("\n7. Getting AI recommendations...")
    recommendations = get_recommendations(student['id'])
    print(f"   Recommendations:")
    for rec in recommendations.get('recommendations', []):
        print(f"   - {rec['reason']} (confidence: {rec['confidence']})")

    # 8. Archive course
    print("\n8. Archiving course...")
    archive = archive_course(course['id'], instructor['id'], "Course outdated, creating new version")
    print(f"   Archived course: {course['title']}")
    print(f"   Archive ID: {archive['id']}")

    # 9. Search archives
    print("\n9. Searching archives...")
    search_results = search_archives("Python", "course")
    print(f"   Found {search_results['count']} archived items")

    # 10. Get archive statistics
    print("\n10. Archive statistics...")
    response = requests.get(f"{BASE_URL}/archives/statistics")
    stats = response.json()
    print(f"   Total archives: {stats['total_archives']}")
    print(f"   Course archives: {stats['course_archives']}")
    print(f"   Archive directory size: {stats['archive_directory_size']}")

    print("\n" + "=" * 50)
    print("Workflow complete!")
    print("=" * 50)


if __name__ == "__main__":
    print("Make sure the LMS server is running on http://localhost:8000")
    print("Start the server with: uvicorn lms.main:app --reload\n")

    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            main()
        else:
            print("Error: Server not responding correctly")
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to server. Please start the server first.")
        print("Run: uvicorn lms.main:app --reload")
