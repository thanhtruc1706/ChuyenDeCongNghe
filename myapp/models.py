from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.urls import reverse
import uuid

# Abstract Base Classes
class TimeStampedModel(models.Model):
    """Abstract base class that provides self-updating created and modified fields."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class SoftDeleteModel(models.Model):
    """Abstract base class that provides soft delete functionality."""
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

# Import custom managers
from .managers import (
    StudentManager, PostManager, CourseManager, EnrollmentManager,
    NotificationManager, SoftDeleteManager, TimeStampedManager
)

# Enhanced Student Model with more field types
class Student(TimeStampedModel, SoftDeleteModel):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('graduated', 'Graduated'),
        ('suspended', 'Suspended'),
    ]

    # Basic fields
    student_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    
    # Personal information
    age = models.PositiveIntegerField(
        validators=[MinValueValidator(5), MaxValueValidator(100)],
        help_text="Student's age (5-100)"
    )
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    
    # Academic information
    grade = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        help_text="Grade level (1-12)"
    )
    gpa = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        validators=[MinValueValidator(0.0), MaxValueValidator(4.0)],
        null=True, 
        blank=True
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Address fields
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='Vietnam')
    postal_code = models.CharField(max_length=10, blank=True)
    
    # File fields
    photo = models.ImageField(upload_to='students/photos/', blank=True, null=True)
    resume = models.FileField(upload_to='students/resumes/', blank=True, null=True)
    
    # Boolean fields
    is_scholarship = models.BooleanField(default=False)
    is_international = models.BooleanField(default=False)
    
    # Text fields
    bio = models.TextField(blank=True, max_length=500)
    notes = models.TextField(blank=True)
    
    # JSON field for additional data
    additional_info = models.JSONField(default=dict, blank=True)
    
    # Custom managers
    objects = StudentManager()
    active = StudentManager()
    
    class Meta:
        db_table = 'students'
        ordering = ['last_name', 'first_name']
        indexes = [
            models.Index(fields=['last_name', 'first_name']),
            models.Index(fields=['email']),
            models.Index(fields=['grade']),
            models.Index(fields=['status']),
        ]
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        constraints = [
            models.CheckConstraint(
                check=models.Q(age__gte=5) & models.Q(age__lte=100),
                name='valid_age_range'
            ),
            models.CheckConstraint(
                check=models.Q(gpa__gte=0.0) & models.Q(gpa__lte=4.0),
                name='valid_gpa_range'
            ),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"
    
    def get_full_name(self):
        """Return the student's full name."""
        return f"{self.first_name} {self.last_name}"
    
    def get_absolute_url(self):
        """Return the URL to access a particular student."""
        return reverse('student-detail', args=[str(self.student_id)])
    
    def get_age(self):
        """Calculate and return the student's age."""
        if self.date_of_birth:
            today = timezone.now().date()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return self.age
    
    def is_eligible_for_scholarship(self):
        """Check if student is eligible for scholarship based on GPA."""
        return self.gpa and self.gpa >= 3.5
    
    def get_academic_status(self):
        """Get a human-readable academic status."""
        if self.gpa:
            if self.gpa >= 3.7:
                return "Excellent"
            elif self.gpa >= 3.0:
                return "Good"
            elif self.gpa >= 2.0:
                return "Satisfactory"
            else:
                return "Needs Improvement"
        return "Not Available"

# Enhanced Post Model
class Post(TimeStampedModel, SoftDeleteModel):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    CATEGORY_CHOICES = [
        ('technology', 'Technology'),
        ('education', 'Education'),
        ('science', 'Science'),
        ('arts', 'Arts'),
        ('business', 'Business'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=250, unique_for_date='publish_date')
    content = models.TextField()
    excerpt = models.TextField(max_length=500, blank=True)
    
    # Author and publishing
    author = models.ForeignKey(
        User, 
        on_delete=models.PROTECT, 
        related_name='posts'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    
    # Dates
    publish_date = models.DateTimeField(default=timezone.now)
    featured_until = models.DateTimeField(null=True, blank=True)
    
    # Media
    featured_image = models.ImageField(upload_to='posts/images/', blank=True, null=True)
    
    # SEO and metadata
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    keywords = models.CharField(max_length=200, blank=True)
    
    # Engagement
    views = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0)
    
    # Tags (Many-to-Many)
    tags = models.ManyToManyField('Tag', blank=True, related_name='posts')
    
    # Custom managers
    objects = PostManager()
    active = PostManager()
    published = PostManager()
    
    class Meta:
        db_table = 'posts'
        ordering = ['-publish_date']
        indexes = [
            models.Index(fields=['status', 'publish_date']),
            models.Index(fields=['category']),
            models.Index(fields=['author']),
        ]
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'
        get_latest_by = 'publish_date'

    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        """Return the URL to access a particular post."""
        return reverse('post-detail', args=[str(self.id)])
    
    def increment_views(self):
        """Increment the view count."""
        self.views += 1
        self.save(update_fields=['views'])
    
    def is_featured(self):
        """Check if the post is currently featured."""
        if self.featured_until:
            return timezone.now() <= self.featured_until
        return False
    
    def get_reading_time(self):
        """Estimate reading time in minutes."""
        words_per_minute = 200
        word_count = len(self.content.split())
        return max(1, round(word_count / words_per_minute))

# Tag Model for Many-to-Many relationship
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#007bff', help_text="Hex color code")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tags'
        ordering = ['name']
        verbose_name = 'Tag'
        verbose_name_plural = 'Tags'

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('tag-detail', args=[self.slug])

# Comment Model for Posts
class Comment(TimeStampedModel, SoftDeleteModel):
    post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE, 
        related_name='comments'
    )
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='comments'
    )
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='replies'
    )
    content = models.TextField()
    is_approved = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'comments'
        ordering = ['created_at']
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'

    def __str__(self):
        return f'Comment by {self.author} on {self.post}'

# Course Model for Students
class Course(TimeStampedModel):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    credits = models.PositiveSmallIntegerField()
    duration_weeks = models.PositiveSmallIntegerField()
    max_students = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    
    # Many-to-Many with Students
    students = models.ManyToManyField(Student, through='Enrollment', related_name='courses')
    
    class Meta:
        db_table = 'courses'
        ordering = ['code']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'

    def __str__(self):
        return f"{self.code} - {self.name}"

# Enrollment Model (Intermediate model for Course-Student relationship)
class Enrollment(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    enrollment_date = models.DateField(auto_now_add=True)
    grade = models.CharField(max_length=2, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'enrollments'
        unique_together = ['student', 'course']
        verbose_name = 'Enrollment'
        verbose_name_plural = 'Enrollments'

    def __str__(self):
        return f"{self.student} - {self.course}"

# Profile Model extending User
class Profile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='profiles/avatars/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    
    # Social media
    twitter = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    
    class Meta:
        db_table = 'profiles'
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'

    def __str__(self):
        return f"{self.user.username}'s profile"
    
    def get_absolute_url(self):
        return reverse('profile', args=[self.user.username])

# Notification Model
class Notification(TimeStampedModel):
    NOTIFICATION_TYPES = [
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='info')
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Optional related object
    content_type = models.ForeignKey('contenttypes.ContentType', on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"{self.title} for {self.recipient}"
    
    def mark_as_read(self):
        """Mark notification as read."""
        self.is_read = True
        self.read_at = timezone.now()
        self.save(update_fields=['is_read', 'read_at'])

# Custom Field Example
class ColorField(models.CharField):
    """Custom field for storing hex color codes."""
    def __init__(self, *args, **kwargs):
        kwargs['max_length'] = 7
        kwargs['default'] = '#000000'
        super().__init__(*args, **kwargs)
    
    def validate(self, value, model_instance):
        super().validate(value, model_instance)
        if value and not value.startswith('#'):
            raise ValueError('Color must start with #')
        if value and len(value) != 7:
            raise ValueError('Color must be 7 characters long (including #)')

# Example of using the custom field
class Theme(models.Model):
    name = models.CharField(max_length=100)
    primary_color = ColorField()
    secondary_color = ColorField()
    accent_color = ColorField()
    
    class Meta:
        db_table = 'themes'
        verbose_name = 'Theme'
        verbose_name_plural = 'Themes'

    def __str__(self):
        return self.name