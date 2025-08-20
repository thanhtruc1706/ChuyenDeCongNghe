from django.db import models
from django.db.models import Q, Count, Avg, Sum, Max, Min
from django.utils import timezone
from datetime import timedelta

class StudentManager(models.Manager):
    """Custom manager for Student model with advanced querying methods."""
    
    def active(self):
        """Return only active students."""
        return self.filter(status='active', is_deleted=False)
    
    def scholarship_students(self):
        """Return only scholarship students."""
        return self.filter(is_scholarship=True, is_deleted=False)
    
    def international_students(self):
        """Return only international students."""
        return self.filter(is_international=True, is_deleted=False)
    
    def by_grade(self, grade):
        """Return students by specific grade."""
        return self.filter(grade=grade, is_deleted=False)
    
    def high_performers(self, min_gpa=3.5):
        """Return students with GPA above minimum threshold."""
        return self.filter(gpa__gte=min_gpa, is_deleted=False)
    
    def needs_improvement(self, max_gpa=2.0):
        """Return students with GPA below threshold."""
        return self.filter(gpa__lte=max_gpa, is_deleted=False)
    
    def by_age_range(self, min_age, max_age):
        """Return students within age range."""
        return self.filter(age__gte=min_age, age__lte=max_age, is_deleted=False)
    
    def search(self, query):
        """Search students by name, email, or student ID."""
        return self.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(student_id__icontains=query),
            is_deleted=False
        )
    
    def get_statistics(self):
        """Get comprehensive student statistics."""
        return {
            'total_students': self.filter(is_deleted=False).count(),
            'active_students': self.active().count(),
            'scholarship_students': self.scholarship_students().count(),
            'international_students': self.international_students().count(),
            'average_gpa': self.filter(gpa__isnull=False, is_deleted=False).aggregate(Avg('gpa'))['gpa__avg'],
            'grade_distribution': self.filter(is_deleted=False).values('grade').annotate(count=Count('id')).order_by('grade'),
        }

class PostManager(models.Manager):
    """Custom manager for Post model with advanced querying methods."""
    
    def published(self):
        """Return only published posts."""
        return self.filter(status='published', is_deleted=False)
    
    def draft(self):
        """Return only draft posts."""
        return self.filter(status='draft', is_deleted=False)
    
    def archived(self):
        """Return only archived posts."""
        return self.filter(status='archived', is_deleted=False)
    
    def featured(self):
        """Return currently featured posts."""
        now = timezone.now()
        return self.filter(
            featured_until__gte=now,
            status='published',
            is_deleted=False
        )
    
    def by_category(self, category):
        """Return posts by specific category."""
        return self.filter(category=category, status='published', is_deleted=False)
    
    def by_author(self, author):
        """Return posts by specific author."""
        return self.filter(author=author, is_deleted=False)
    
    def by_tag(self, tag):
        """Return posts by specific tag."""
        return self.filter(tags=tag, status='published', is_deleted=False)
    
    def popular(self, days=30, min_views=10):
        """Return popular posts based on views in recent days."""
        cutoff_date = timezone.now() - timedelta(days=days)
        return self.filter(
            publish_date__gte=cutoff_date,
            views__gte=min_views,
            status='published',
            is_deleted=False
        ).order_by('-views')
    
    def recent(self, days=7):
        """Return recent posts."""
        cutoff_date = timezone.now() - timedelta(days=days)
        return self.filter(
            publish_date__gte=cutoff_date,
            status='published',
            is_deleted=False
        ).order_by('-publish_date')
    
    def search(self, query):
        """Search posts by title, content, or excerpt."""
        return self.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(excerpt__icontains=query),
            is_deleted=False
        )
    
    def get_statistics(self):
        """Get comprehensive post statistics."""
        return {
            'total_posts': self.filter(is_deleted=False).count(),
            'published_posts': self.published().count(),
            'draft_posts': self.draft().count(),
            'archived_posts': self.archived().count(),
            'total_views': self.filter(is_deleted=False).aggregate(Sum('views'))['views__sum'] or 0,
            'total_likes': self.filter(is_deleted=False).aggregate(Sum('likes'))['likes__sum'] or 0,
            'category_distribution': self.filter(is_deleted=False).values('category').annotate(count=Count('id')),
        }

class CourseManager(models.Manager):
    """Custom manager for Course model with advanced querying methods."""
    
    def active(self):
        """Return only active courses."""
        return self.filter(is_active=True)
    
    def by_credits(self, credits):
        """Return courses by specific credit count."""
        return self.filter(credits=credits, is_active=True)
    
    def available(self):
        """Return courses that haven't reached maximum capacity."""
        return self.filter(
            is_active=True
        ).annotate(
            current_students=Count('students')
        ).filter(
            current_students__lt=models.F('max_students')
        )
    
    def full(self):
        """Return courses that have reached maximum capacity."""
        return self.filter(
            is_active=True
        ).annotate(
            current_students=Count('students')
        ).filter(
            current_students__gte=models.F('max_students')
        )
    
    def popular(self, min_enrollments=5):
        """Return popular courses based on enrollment count."""
        return self.filter(
            is_active=True
        ).annotate(
            enrollment_count=Count('students')
        ).filter(
            enrollment_count__gte=min_enrollments
        ).order_by('-enrollment_count')
    
    def search(self, query):
        """Search courses by name, code, or description."""
        return self.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query),
            is_active=True
        )

class EnrollmentManager(models.Manager):
    """Custom manager for Enrollment model with advanced querying methods."""
    
    def active(self):
        """Return only active enrollments."""
        return self.filter(is_active=True)
    
    def by_student(self, student):
        """Return enrollments for specific student."""
        return self.filter(student=student, is_active=True)
    
    def by_course(self, course):
        """Return enrollments for specific course."""
        return self.filter(course=course, is_active=True)
    
    def by_grade(self, grade):
        """Return enrollments with specific grade."""
        return self.filter(grade=grade, is_active=True)
    
    def high_achievers(self, min_grade='A-'):
        """Return enrollments with high grades."""
        high_grades = ['A+', 'A', 'A-']
        return self.filter(grade__in=high_grades, is_active=True)
    
    def needs_help(self, max_grade='C'):
        """Return enrollments with low grades."""
        low_grades = ['C', 'C-', 'D+', 'D', 'D-', 'F']
        return self.filter(grade__in=low_grades, is_active=True)
    
    def get_student_gpa(self, student):
        """Calculate GPA for a specific student."""
        enrollments = self.filter(student=student, is_active=True, grade__isnull=False)
        grade_points = {
            'A+': 4.0, 'A': 4.0, 'A-': 3.7,
            'B+': 3.3, 'B': 3.0, 'B-': 2.7,
            'C+': 2.3, 'C': 2.0, 'C-': 1.7,
            'D+': 1.3, 'D': 1.0, 'D-': 0.7,
            'F': 0.0, 'P': None, 'NP': None
        }
        
        total_points = 0
        total_credits = 0
        
        for enrollment in enrollments:
            if enrollment.grade in grade_points and grade_points[enrollment.grade] is not None:
                total_points += grade_points[enrollment.grade] * enrollment.course.credits
                total_credits += enrollment.course.credits
        
        return round(total_points / total_credits, 2) if total_credits > 0 else 0.0

class NotificationManager(models.Manager):
    """Custom manager for Notification model with advanced querying methods."""
    
    def unread(self):
        """Return only unread notifications."""
        return self.filter(is_read=False)
    
    def read(self):
        """Return only read notifications."""
        return self.filter(is_read=True)
    
    def by_recipient(self, recipient):
        """Return notifications for specific recipient."""
        return self.filter(recipient=recipient)
    
    def by_type(self, notification_type):
        """Return notifications by specific type."""
        return self.filter(notification_type=notification_type)
    
    def recent(self, days=7):
        """Return recent notifications."""
        cutoff_date = timezone.now() - timedelta(days=days)
        return self.filter(created_at__gte=cutoff_date)
    
    def mark_all_as_read(self, recipient):
        """Mark all notifications as read for a recipient."""
        return self.filter(recipient=recipient, is_read=False).update(
            is_read=True,
            read_at=timezone.now()
        )
    
    def get_unread_count(self, recipient):
        """Get count of unread notifications for a recipient."""
        return self.filter(recipient=recipient, is_read=False).count()

class SoftDeleteManager(models.Manager):
    """Custom manager for soft delete functionality."""
    
    def get_queryset(self):
        """Return only non-deleted objects."""
        return super().get_queryset().filter(is_deleted=False)
    
    def all_with_deleted(self):
        """Return all objects including deleted ones."""
        return super().get_queryset()
    
    def deleted(self):
        """Return only deleted objects."""
        return super().get_queryset().filter(is_deleted=True)
    
    def restore(self, pk):
        """Restore a deleted object."""
        obj = self.all_with_deleted().get(pk=pk)
        obj.is_deleted = False
        obj.deleted_at = None
        obj.save()
        return obj

class TimeStampedManager(models.Manager):
    """Custom manager for time-stamped models."""
    
    def created_today(self):
        """Return objects created today."""
        today = timezone.now().date()
        return self.filter(created_at__date=today)
    
    def created_this_week(self):
        """Return objects created this week."""
        today = timezone.now().date()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        return self.filter(created_at__date__range=[start_of_week, end_of_week])
    
    def created_this_month(self):
        """Return objects created this month."""
        today = timezone.now().date()
        start_of_month = today.replace(day=1)
        if today.month == 12:
            end_of_month = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end_of_month = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
        return self.filter(created_at__date__range=[start_of_month, end_of_month])
    
    def updated_recently(self, hours=24):
        """Return objects updated in recent hours."""
        cutoff_time = timezone.now() - timedelta(hours=hours)
        return self.filter(updated_at__gte=cutoff_time)
