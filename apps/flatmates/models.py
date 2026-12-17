from django.db import models
from django.conf import settings


class FlatmateListing(models.Model):
    REQUEST_TYPE_CHOICES = [
        ('NEED_ROOMMATE', 'Need a Roommate (I have a room/flat)'),
        ('NEED_ROOM', 'Need a Room (Looking for room/flatmate)'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('fulfilled', 'Fulfilled'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='flatmate_listings')
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPE_CHOICES, db_index=True)
    title = models.CharField(max_length=180)
    description = models.TextField()
    city = models.CharField(max_length=100, default='Indore', db_index=True)
    locality = models.CharField(max_length=150, db_index=True)
    property_type = models.CharField(max_length=60, default='2 BHK Flat', blank=True)
    total_rent = models.PositiveIntegerField(blank=True, null=True)
    budget_min = models.PositiveIntegerField(default=5000)
    budget_max = models.PositiveIntegerField(default=10000)
    available_spaces = models.PositiveSmallIntegerField(default=1, blank=True, null=True)
    bedrooms = models.PositiveSmallIntegerField(blank=True, null=True)
    available_from = models.DateField(blank=True, null=True)
    photo = models.ImageField(upload_to='flatmates/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_request_type_display()}] {self.title}"

    @property
    def view_count(self):
        return self.views.count()

    @property
    def enquiry_count(self):
        return self.enquiries.count()


class FlatmatePreference(models.Model):
    GENDER_CHOICES = [('any', 'Any'), ('male', 'Male'), ('female', 'Female')]
    OCCUPATION_CHOICES = [('any', 'Any'), ('student', 'Student'), ('working_professional', 'Working Professional'), ('family', 'Family')]
    FOOD_CHOICES = [('any', 'Any'), ('veg', 'Vegetarian'), ('non_veg', 'Non-Vegetarian')]
    YES_NO_ANY = [('any', 'Flexible'), ('no', 'No'), ('yes', 'Okay')]

    listing = models.OneToOneField(FlatmateListing, on_delete=models.CASCADE, related_name='preferences')
    gender_pref = models.CharField(max_length=20, choices=GENDER_CHOICES, default='any')
    occupation_pref = models.CharField(max_length=30, choices=OCCUPATION_CHOICES, default='any')
    food_pref = models.CharField(max_length=20, choices=FOOD_CHOICES, default='any')
    smoking_pref = models.CharField(max_length=10, choices=YES_NO_ANY, default='no')
    pet_pref = models.CharField(max_length=10, choices=YES_NO_ANY, default='any')
    lifestyle_tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated: Non-Smoker, Clean, Vegetarian, Quiet")

    @property
    def tag_list(self):
        return [t.strip() for t in self.lifestyle_tags.split(',') if t.strip()]
