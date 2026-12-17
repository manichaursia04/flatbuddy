from django.contrib import admin
from .models import FlatmateListing, FlatmatePreference

class FlatmatePreferenceInline(admin.StackedInline):
    model = FlatmatePreference
    can_delete = False

@admin.register(FlatmateListing)
class FlatmateListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'request_type', 'locality', 'budget_min', 'budget_max', 'status', 'is_approved')
    list_filter = ('request_type', 'city', 'status', 'is_approved')
    inlines = [FlatmatePreferenceInline]
