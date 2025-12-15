"""
Archive Service for Learning Management System
Handles archiving and restoration of courses, lessons, and resources
"""
import json
import os
import shutil
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from sqlalchemy.orm import Session
from models import Archive, Course, Lesson, Resource, User


class ArchiveService:
    """
    Service for archiving and managing archived content

    Features:
    - Archive courses, lessons, and resources
    - Store complete snapshots of archived items
    - Full-text search across archived content
    - Restore archived items
    - Export archives to files
    - Archive versioning and history
    """

    def __init__(self, archive_directory: str = "./archives"):
        """
        Initialize Archive Service

        Args:
            archive_directory: Directory to store archived files
        """
        self.archive_directory = Path(archive_directory)
        self.archive_directory.mkdir(parents=True, exist_ok=True)

    def archive_course(self, db: Session, course_id: int,
                      archived_by: int, reason: str = "") -> Archive:
        """
        Archive a complete course with all its lessons and resources

        Args:
            db: Database session
            course_id: ID of the course to archive
            archived_by: User ID who is archiving
            reason: Reason for archiving

        Returns:
            Archive record
        """
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise ValueError(f"Course {course_id} not found")

        # Create complete snapshot
        course_data = {
            "id": course.id,
            "title": course.title,
            "description": course.description,
            "instructor_id": course.instructor_id,
            "category": course.category,
            "difficulty_level": course.difficulty_level,
            "created_at": course.created_at.isoformat() if course.created_at else None,
            "lessons": []
        }

        # Include all lessons
        for lesson in course.lessons:
            lesson_data = {
                "id": lesson.id,
                "title": lesson.title,
                "content": lesson.content,
                "order": lesson.order,
                "lesson_type": lesson.lesson_type,
                "resources": []
            }

            # Include all resources
            for resource in lesson.resources:
                resource_data = {
                    "id": resource.id,
                    "title": resource.title,
                    "resource_type": resource.resource_type,
                    "url": resource.url,
                    "description": resource.description
                }
                lesson_data["resources"].append(resource_data)

            course_data["lessons"].append(lesson_data)

        # Create searchable content for full-text search
        searchable_content = self._create_searchable_content(course_data)

        # Create archive record
        archive = Archive(
            entity_type="course",
            entity_id=course_id,
            archived_data=course_data,
            archived_by=archived_by,
            archived_at=datetime.utcnow(),
            archive_reason=reason,
            searchable_content=searchable_content
        )

        db.add(archive)

        # Mark course as archived
        course.is_archived = True
        course.archived_at = datetime.utcnow()

        db.commit()
        db.refresh(archive)

        # Export to file
        self._export_archive_to_file(archive)

        return archive

    def archive_lesson(self, db: Session, lesson_id: int,
                      archived_by: int, reason: str = "") -> Archive:
        """
        Archive a single lesson with its resources

        Args:
            db: Database session
            lesson_id: ID of the lesson to archive
            archived_by: User ID who is archiving
            reason: Reason for archiving

        Returns:
            Archive record
        """
        lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
        if not lesson:
            raise ValueError(f"Lesson {lesson_id} not found")

        lesson_data = {
            "id": lesson.id,
            "title": lesson.title,
            "content": lesson.content,
            "course_id": lesson.course_id,
            "order": lesson.order,
            "lesson_type": lesson.lesson_type,
            "resources": []
        }

        for resource in lesson.resources:
            resource_data = {
                "id": resource.id,
                "title": resource.title,
                "resource_type": resource.resource_type,
                "url": resource.url,
                "description": resource.description
            }
            lesson_data["resources"].append(resource_data)

        searchable_content = self._create_searchable_content(lesson_data)

        archive = Archive(
            entity_type="lesson",
            entity_id=lesson_id,
            archived_data=lesson_data,
            archived_by=archived_by,
            archived_at=datetime.utcnow(),
            archive_reason=reason,
            searchable_content=searchable_content
        )

        db.add(archive)

        lesson.is_archived = True
        db.commit()
        db.refresh(archive)

        self._export_archive_to_file(archive)

        return archive

    def search_archives(self, db: Session, query: str,
                       entity_type: Optional[str] = None) -> List[Archive]:
        """
        Search through archived content

        Args:
            db: Database session
            query: Search query
            entity_type: Optional filter by entity type

        Returns:
            List of matching archives
        """
        archives_query = db.query(Archive)

        if entity_type:
            archives_query = archives_query.filter(Archive.entity_type == entity_type)

        # Simple text search (in production, use full-text search)
        query_lower = query.lower()
        all_archives = archives_query.all()

        matching_archives = [
            archive for archive in all_archives
            if query_lower in (archive.searchable_content or "").lower()
        ]

        return matching_archives

    def restore_course(self, db: Session, archive_id: int) -> Course:
        """
        Restore a course from archive

        Args:
            db: Database session
            archive_id: Archive ID to restore from

        Returns:
            Restored course
        """
        archive = db.query(Archive).filter(Archive.id == archive_id).first()
        if not archive or archive.entity_type != "course":
            raise ValueError("Course archive not found")

        course_data = archive.archived_data

        # Check if course already exists
        existing_course = db.query(Course).filter(
            Course.id == course_data["id"]
        ).first()

        if existing_course:
            existing_course.is_archived = False
            existing_course.archived_at = None
            db.commit()
            return existing_course

        # Create new course from archived data
        course = Course(
            title=course_data["title"],
            description=course_data["description"],
            instructor_id=course_data["instructor_id"],
            category=course_data["category"],
            difficulty_level=course_data["difficulty_level"],
            is_archived=False
        )

        db.add(course)
        db.commit()
        db.refresh(course)

        # Restore lessons
        for lesson_data in course_data.get("lessons", []):
            lesson = Lesson(
                course_id=course.id,
                title=lesson_data["title"],
                content=lesson_data["content"],
                order=lesson_data["order"],
                lesson_type=lesson_data["lesson_type"]
            )
            db.add(lesson)
            db.commit()
            db.refresh(lesson)

            # Restore resources
            for resource_data in lesson_data.get("resources", []):
                resource = Resource(
                    lesson_id=lesson.id,
                    title=resource_data["title"],
                    resource_type=resource_data["resource_type"],
                    url=resource_data["url"],
                    description=resource_data["description"]
                )
                db.add(resource)

        archive.restore_count += 1
        db.commit()

        return course

    def get_archive_statistics(self, db: Session) -> Dict:
        """
        Get statistics about archived content

        Args:
            db: Database session

        Returns:
            Dictionary with archive statistics
        """
        total_archives = db.query(Archive).count()
        course_archives = db.query(Archive).filter(
            Archive.entity_type == "course"
        ).count()
        lesson_archives = db.query(Archive).filter(
            Archive.entity_type == "lesson"
        ).count()

        return {
            "total_archives": total_archives,
            "course_archives": course_archives,
            "lesson_archives": lesson_archives,
            "archive_directory_size": self._get_directory_size(),
            "oldest_archive": self._get_oldest_archive(db),
            "newest_archive": self._get_newest_archive(db)
        }

    def _create_searchable_content(self, data: Dict) -> str:
        """Create searchable text from archived data"""
        searchable = []

        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str):
                    searchable.append(value)
                elif isinstance(value, list):
                    for item in value:
                        searchable.append(self._create_searchable_content(item))
                elif isinstance(value, dict):
                    searchable.append(self._create_searchable_content(value))

        return " ".join(str(s) for s in searchable if s)

    def _export_archive_to_file(self, archive: Archive):
        """Export archive to JSON file"""
        filename = f"{archive.entity_type}_{archive.entity_id}_{archive.id}.json"
        filepath = self.archive_directory / filename

        export_data = {
            "archive_id": archive.id,
            "entity_type": archive.entity_type,
            "entity_id": archive.entity_id,
            "archived_at": archive.archived_at.isoformat() if archive.archived_at else None,
            "archive_reason": archive.archive_reason,
            "data": archive.archived_data
        }

        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)

    def _get_directory_size(self) -> str:
        """Get size of archive directory"""
        total_size = sum(
            f.stat().st_size for f in self.archive_directory.glob('**/*') if f.is_file()
        )
        # Convert to human readable
        for unit in ['B', 'KB', 'MB', 'GB']:
            if total_size < 1024.0:
                return f"{total_size:.2f} {unit}"
            total_size /= 1024.0
        return f"{total_size:.2f} TB"

    def _get_oldest_archive(self, db: Session) -> Optional[str]:
        """Get oldest archive date"""
        archive = db.query(Archive).order_by(Archive.archived_at.asc()).first()
        return archive.archived_at.isoformat() if archive and archive.archived_at else None

    def _get_newest_archive(self, db: Session) -> Optional[str]:
        """Get newest archive date"""
        archive = db.query(Archive).order_by(Archive.archived_at.desc()).first()
        return archive.archived_at.isoformat() if archive and archive.archived_at else None
