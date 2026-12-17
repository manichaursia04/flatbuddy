import json
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib import messages
from apps.properties.models import Property
from apps.flatmates.models import FlatmateListing
from apps.interactions.models import Favorite


def home(request):
    popular_properties = Property.objects.filter(is_approved=True, status='available').prefetch_related('images', 'views')[:4]
    recent_properties = Property.objects.filter(is_approved=True, status='available').prefetch_related('images', 'views')[4:8]
    if not recent_properties:
        recent_properties = popular_properties
    featured_flatmates = FlatmateListing.objects.filter(is_approved=True, status='active').select_related('user', 'user__profile', 'preferences')[:4]

    saved_prop_ids = set()
    saved_fm_ids = set()
    if request.user.is_authenticated:
        saved_prop_ids = set(Favorite.objects.filter(user=request.user, property__isnull=False).values_list('property_id', flat=True))
        saved_fm_ids = set(Favorite.objects.filter(user=request.user, flatmate_listing__isnull=False).values_list('flatmate_listing_id', flat=True))

    localities = [
        {'name': 'Vijay Nagar', 'tag': 'IT Hub & Professionals', 'count': Property.objects.filter(locality__icontains='Vijay Nagar').count()},
        {'name': 'Bhawarkua', 'tag': 'Students & Coaching', 'count': Property.objects.filter(locality__icontains='Bhawarkua').count()},
        {'name': 'Palasia', 'tag': 'Central & Family', 'count': Property.objects.filter(locality__icontains='Palasia').count()},
        {'name': 'Rajwada', 'tag': 'Heritage & Budget', 'count': Property.objects.filter(locality__icontains='Rajwada').count()},
        {'name': 'Saket Nagar', 'tag': 'Peaceful & Premium', 'count': Property.objects.filter(locality__icontains='Saket').count()},
        {'name': 'LIG / AB Road', 'tag': 'Great Connectivity', 'count': Property.objects.filter(locality__icontains='LIG').count()},
    ]

    return render(request, 'core/home.html', {
        'popular_properties': popular_properties,
        'recent_properties': recent_properties,
        'featured_flatmates': featured_flatmates,
        'localities': localities,
        'saved_prop_ids': saved_prop_ids,
        'saved_fm_ids': saved_fm_ids,
    })


def about(request):
    return render(request, 'core/static_page.html', {'page_title': 'About FlatBuddy', 'page_key': 'about'})


def contact(request):
    if request.method == 'POST':
        messages.success(request, "Thanks for reaching out! Our Indore support team will reply soon.")
    return render(request, 'core/contact.html')


def privacy(request):
    return render(request, 'core/static_page.html', {'page_title': 'Privacy Policy', 'page_key': 'privacy'})


def terms(request):
    return render(request, 'core/static_page.html', {'page_title': 'Terms & Conditions', 'page_key': 'terms'})


def safety(request):
    return render(request, 'core/static_page.html', {'page_title': 'Safety Guidelines', 'page_key': 'safety'})


def buddy_assistant_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        data = json.loads(request.body.decode('utf-8'))
        text = data.get('message', '').lower().strip()
    except Exception:
        text = ''

    if any(k in text for k in ['flat', 'rent', 'bhk', 'pg', 'room', 'property', 'indore']) and 'list' not in text:
        reply = "You can browse verified flats, independent rooms, and PGs in Indore on the Find Flats page. Use filters for locality (Vijay Nagar, Bhawarkua, Palasia), rent range, and furnishing."
        link = {'label': 'Browse Flats', 'url': '/find-flats/'}
    elif any(k in text for k in ['flatmate', 'roommate', 'buddy', 'share', 'requirement']):
        reply = "FlatBuddy has a two-way Flatmate Marketplace! You can browse people who need a roommate or need a room, or publish your own requirement in under a minute."
        link = {'label': 'Go to Find Flatmates', 'url': '/find-flatmates/'}
    elif any(k in text for k in ['list', 'owner', 'post', 'publish']):
        reply = "Have a property or vacant room? Click 'List Property' in the top menu to add rent, deposit, amenities, and photos. Your exact street address stays private."
        link = {'label': 'List Your Property', 'url': '/property/create/'}
    elif any(k in text for k in ['how', 'work', 'guide', 'start']):
        reply = "FlatBuddy works in 3 simple steps: 1) Search listings or post your requirement. 2) Connect with verified owners or flatmates. 3) Chat directly on FlatBuddy and finalize safely!"
        link = {'label': 'View Dashboard', 'url': '/dashboard/'}
    elif any(k in text for k in ['safe', 'scam', 'verify', 'trust', 'report', 'block']):
        reply = "Safety first! Always visit the property in person before paying any deposit, keep communication inside FlatBuddy Chat, and use the Report or Block buttons if anything feels suspicious."
        link = {'label': 'Read Safety Guidelines', 'url': '/safety/'}
    elif any(k in text for k in ['support', 'contact', 'help', 'email', 'phone']):
        reply = "Need human help? You can reach the FlatBuddy Indore support team through our Contact page."
        link = {'label': 'Contact Support', 'url': '/contact/'}
    else:
        reply = "Hi! I'm Buddy, your FlatBuddy Assistant. Ask me about finding flats in Indore, finding a flatmate, posting a requirement, listing a property, or safety tips!"
        link = None

    return JsonResponse({'reply': reply, 'link': link})
