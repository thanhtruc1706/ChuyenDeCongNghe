from django.db.models.signals import post_save, post_delete, pre_save, m2m_changed
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.cache import cache
from django.utils import timezone
from .models import (
    Student, Post, Tag, Comment, Course,
    Enrollment, Profile, Notification, Theme
)

# Student signals
@receiver(post_save, sender=Student)
def student_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Student model."""
    if created:
        # Create notification for new student registration
        try:
            admin_user = User.objects.filter(is_superuser=True).first()
            if admin_user:
                Notification.objects.create(
                    recipient=admin_user,
                    title=f"New Student Registration",
                    message=f"Student {instance.get_full_name()} has been registered.",
                    notification_type='info'
                )
        except Exception:
            pass  # Ignore notification errors
        
        # Invalidate cache
        cache.delete('student_statistics')
    
    # Cache the student instance
    cache.set(f'student_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Student)
def student_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Student model."""
    cache.delete(f'student_{instance.pk}')
    cache.delete('student_statistics')

# Post signals
@receiver(post_save, sender=Post)
def post_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Post model."""
    if created:
        # Create notification for new post
        try:
            admin_user = User.objects.filter(is_superuser=True).first()
            if admin_user:
                Notification.objects.create(
                    recipient=admin_user,
                    title=f"New Post Created",
                    message=f"Post '{instance.title}' has been created by {instance.author.username}.",
                    notification_type='info'
                )
        except Exception:
            pass
        
        # Invalidate cache
        cache.delete('post_statistics')
    
    # Cache the post instance
    cache.set(f'post_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Post)
def post_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Post model."""
    cache.delete(f'post_{instance.pk}')
    cache.delete('post_statistics')

# Tag signals
@receiver(post_save, sender=Tag)
def tag_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Tag model."""
    if created:
        cache.delete('tag_statistics')
    cache.set(f'tag_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Tag)
def tag_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Tag model."""
    cache.delete(f'tag_{instance.pk}')
    cache.delete('tag_statistics')

# Course signals
@receiver(post_save, sender=Course)
def course_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Course model."""
    if created:
        cache.delete('course_statistics')
    cache.set(f'course_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Course)
def course_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Course model."""
    cache.delete(f'course_{instance.pk}')
    cache.delete('course_statistics')

# Enrollment signals
@receiver(post_save, sender=Enrollment)
def enrollment_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Enrollment model."""
    if created:
        # Create notification for new enrollment
        try:
            Notification.objects.create(
                recipient=instance.student.user if hasattr(instance.student, 'user') else None,
                title=f"Course Enrollment Confirmed",
                message=f"You have been successfully enrolled in {instance.course.name}.",
                notification_type='success'
            )
        except Exception:
            pass
        
        cache.delete('enrollment_statistics')
    
    cache.set(f'enrollment_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Enrollment)
def enrollment_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Enrollment model."""
    cache.delete(f'enrollment_{instance.pk}')
    cache.delete('enrollment_statistics')

# Notification signals
@receiver(post_save, sender=Notification)
def notification_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Notification model."""
    if created:
        cache.delete(f'notification_count_{instance.recipient.pk}')
    cache.set(f'notification_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Notification)
def notification_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Notification model."""
    cache.delete(f'notification_{instance.pk}')
    cache.delete(f'notification_count_{instance.recipient.pk}')

# Theme signals
@receiver(post_save, sender=Theme)
def theme_post_save(sender, instance, created, **kwargs):
    """Handle post-save events for Theme model."""
    cache.set(f'theme_{instance.pk}', instance, 3600)

@receiver(post_delete, sender=Theme)
def theme_post_delete(sender, instance, **kwargs):
    """Handle post-delete events for Theme model."""
    cache.delete(f'theme_{instance.pk}')

# Pre-save signals for data validation and manipulation
@receiver(pre_save, sender=Student)
def student_pre_save(sender, instance, **kwargs):
    """Handle pre-save events for Student model."""
    # Ensure email is lowercase
    if instance.email:
        instance.email = instance.email.lower()
    
    # Calculate age from date of birth if not provided
    if instance.date_of_birth and not instance.age:
        today = timezone.now().date()
        instance.age = today.year - instance.date_of_birth.year - (
            (today.month, today.day) < (instance.date_of_birth.month, instance.date_of_birth.day)
        )

@receiver(pre_save, sender=Post)
def post_pre_save(sender, instance, **kwargs):
    """Handle pre-save events for Post model."""
    # Generate slug from title if not provided
    if not instance.slug:
        from django.utils.text import slugify
        instance.slug = slugify(instance.title)
    
    # Generate meta tags if not provided
    if not instance.meta_title:
        instance.meta_title = instance.title[:60]
    
    if not instance.meta_description and instance.excerpt:
        instance.meta_description = instance.excerpt[:160]
    elif not instance.meta_description:
        instance.meta_description = instance.content[:160]

# User profile creation signal
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a profile for new users."""
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save user profile when user is saved."""
    if hasattr(instance, 'profile'):
        instance.profile.save()

# M2M signals
@receiver(m2m_changed, sender=Post.tags.through)
def post_tags_changed(sender, instance, action, pk_set, **kwargs):
    """Handle many-to-many changes for Post tags."""
    if action in ['post_add', 'post_remove', 'post_clear']:
        cache.delete(f'post_{instance.pk}')
        cache.delete('post_statistics')
