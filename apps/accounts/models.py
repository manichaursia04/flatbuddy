from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False, help_text="Only set to True after admin verification.")
    is_online = models.BooleanField(default=False)

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def display_name(self):
        return self.get_full_name().strip() or self.username


class UserProfile(models.Model):
    OCCUPATION_CHOICES = [
        ('student', 'Student'),
        ('working_professional', 'Working Professional'),
        ('family', 'Family'),
        ('property_owner', 'Property Owner / Manager'),
        ('other', 'Other'),
    ]

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    occupation = models.CharField(max_length=30, choices=OCCUPATION_CHOICES, default='student')
    age = models.PositiveIntegerField(blank=True, null=True)
    city = models.CharField(max_length=100, default='Indore')
    bio = models.TextField(blank=True)
    notify_on_save = models.BooleanField(default=True)
    notify_on_message = models.BooleanField(default=True)
    show_phone_publicly = models.BooleanField(default=False)

    def __str__(self):
        return f"Profile of {self.user.username}"


@receiver(post_save, sender=CustomUser)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        UserProfile.objects.get_or_create(user=instance)
