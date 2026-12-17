from django.db import models
from django.conf import settings


class Property(models.Model):
    CATEGORY_CHOICES = [
        ('flat', 'Flat / Apartment'),
        ('independent_room', 'Independent Room'),
        ('pg', 'PG / Hostel'),
        ('shared_room', 'Shared Room'),
    ]
    FURNISHING_CHOICES = [
        ('furnished', 'Fully Furnished'),
        ('semi_furnished', 'Semi-Furnished'),
        ('unfurnished', 'Unfurnished'),
    ]
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('rented', 'Rented'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='properties')
    title = models.CharField(max_length=180)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='flat')
    city = models.CharField(max_length=100, default='Indore', db_index=True)
    locality = models.CharField(max_length=150, db_index=True)
    private_address = models.CharField(max_length=255, help_text="Kept private; never displayed publicly.")
    monthly_rent = models.PositiveIntegerField(db_index=True)
    security_deposit = models.PositiveIntegerField(default=0)
    bedrooms = models.PositiveSmallIntegerField(default=1)
    bathrooms = models.PositiveSmallIntegerField(default=1)
    area_sqft = models.PositiveIntegerField(blank=True, null=True)
    furnishing = models.CharField(max_length=20, choices=FURNISHING_CHOICES, default='semi_furnished')
    available_date = models.DateField(blank=True, null=True)
    amenities = models.CharField(max_length=300, blank=True, help_text="Comma-separated: Wi-Fi, AC, Parking, Power Backup")
    contact_preference = models.CharField(max_length=50, default='Chat & Enquiry')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Properties'

    def __str__(self):
        return f"{self.title} - {self.locality}, {self.city}"

    @property
    def primary_image(self):
        img = self.images.filter(is_primary=True).first() or self.images.first()
        return img.image.url if img and img.image else None

    @property
    def amenity_list(self):
        return [a.strip() for a in self.amenities.split(',') if a.strip()]

    @property
    def view_count(self):
        return self.views.count()

    @property
    def bhk_label(self):
        if self.category == 'pg':
            return 'PG / Hostel'
        if self.bedrooms == 0:
            return '1 RK'
        return f"{self.bedrooms} BHK"


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='properties/')
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.property.title}"
