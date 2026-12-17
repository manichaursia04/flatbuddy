import hashlib
from datetime import timedelta
from django.utils import timezone
from .models import ListingView


def get_visitor_hash(request):
    if request.user.is_authenticated:
        raw = f"user:{request.user.pk}"
    else:
        if not request.session.session_key:
            request.session.save()
        ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', '')).split(',')[0].strip()
        ua = request.META.get('HTTP_USER_AGENT', '')[:80]
        raw = f"anon:{request.session.session_key}:{ip}:{ua}"
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def record_listing_view(request, property_obj=None, flatmate_obj=None):
    if property_obj and request.user.is_authenticated and property_obj.owner_id == request.user.id:
        return False
    if flatmate_obj and request.user.is_authenticated and flatmate_obj.user_id == request.user.id:
        return False

    visitor_hash = get_visitor_hash(request)
    cutoff = timezone.now() - timedelta(minutes=30)

    filters = {'visitor_hash': visitor_hash, 'viewed_at__gte': cutoff}
    if property_obj:
        filters['property'] = property_obj
    elif flatmate_obj:
        filters['flatmate_listing'] = flatmate_obj
    else:
        return False

    if ListingView.objects.filter(**filters).exists():
        return False

    ListingView.objects.create(
        property=property_obj,
        flatmate_listing=flatmate_obj,
        viewer=request.user if request.user.is_authenticated else None,
        visitor_hash=visitor_hash,
    )
    return True
