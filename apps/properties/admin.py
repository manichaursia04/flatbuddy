from django.contrib import admin
from .models import Property, PropertyImage

class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'locality', 'city', 'monthly_rent', 'status', 'is_approved', 'created_at')
    list_filter = ('city', 'category', 'furnishing', 'status', 'is_approved')
    search_fields = ('title', 'locality', 'city', 'owner__username')
    inlines = [PropertyImageInline]
