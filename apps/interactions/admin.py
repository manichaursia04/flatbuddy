from django.contrib import admin
from .models import ListingView, Enquiry, Favorite, Notification, Review, Report, BlockedUser

admin.site.register(ListingView)
admin.site.register(Enquiry)
admin.site.register(Favorite)
admin.site.register(Notification)
admin.site.register(Review)
admin.site.register(Report)
admin.site.register(BlockedUser)
