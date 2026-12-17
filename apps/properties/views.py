from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Property, PropertyImage
from .forms import PropertyForm
from apps.interactions.utils import record_listing_view
from apps.interactions.models import Favorite


def find_flats(request):
    qs = Property.objects.filter(is_approved=True, status='available').select_related('owner').prefetch_related('images', 'views')

    q = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    locality = request.GET.get('locality', '').strip()
    category = request.GET.get('category', '').strip()
    min_rent = request.GET.get('min_rent', '').strip()
    max_rent = request.GET.get('max_rent', '').strip()
    bedrooms = request.GET.get('bedrooms', '').strip()
    furnishing = request.GET.get('furnishing', '').strip()
    bathrooms = request.GET.get('bathrooms', '').strip()
    amenity = request.GET.get('amenity', '').strip()
    sort = request.GET.get('sort', 'newest')

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(locality__icontains=q) | Q(description__icontains=q) | Q(amenities__icontains=q))
    if city:
        qs = qs.filter(city__icontains=city)
    if locality:
        qs = qs.filter(locality__icontains=locality)
    if category:
        qs = qs.filter(category=category)
    if min_rent.isdigit():
        qs = qs.filter(monthly_rent__gte=int(min_rent))
    if max_rent.isdigit():
        qs = qs.filter(monthly_rent__lte=int(max_rent))
    if bedrooms.isdigit():
        qs = qs.filter(bedrooms=int(bedrooms))
    if furnishing:
        qs = qs.filter(furnishing=furnishing)
    if bathrooms.isdigit():
        qs = qs.filter(bathrooms__gte=int(bathrooms))
    if amenity:
        qs = qs.filter(amenities__icontains=amenity)

    if sort == 'price_low':
        qs = qs.order_by('monthly_rent')
    elif sort == 'price_high':
        qs = qs.order_by('-monthly_rent')
    else:
        qs = qs.order_by('-created_at')

    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(Favorite.objects.filter(user=request.user, property__isnull=False).values_list('property_id', flat=True))

    return render(request, 'properties/find_flats.html', {
        'properties': qs,
        'saved_ids': saved_ids,
        'filters': request.GET,
        'total_count': qs.count(),
    })


def property_detail(request, pk):
    prop = get_object_or_404(Property.objects.select_related('owner', 'owner__profile').prefetch_related('images', 'views'), pk=pk)
    record_listing_view(request, property_obj=prop)

    is_saved = False
    if request.user.is_authenticated:
        is_saved = Favorite.objects.filter(user=request.user, property=prop).exists()

    similar = Property.objects.filter(city=prop.city, status='available', is_approved=True).exclude(pk=prop.pk)[:3]
    return render(request, 'properties/property_detail.html', {
        'property': prop,
        'is_saved': is_saved,
        'similar_properties': similar,
    })


@login_required
def property_create(request):
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        if form.is_valid():
            prop = form.save(commit=False)
            prop.owner = request.user
            prop.save()
            images = request.FILES.getlist('images')
            for idx, img in enumerate(images[:10]):
                PropertyImage.objects.create(property=prop, image=img, is_primary=(idx == 0))
            messages.success(request, "Your property has been published!")
            return redirect('properties:detail', pk=prop.pk)
    else:
        form = PropertyForm(initial={'city': 'Indore'})
    return render(request, 'properties/property_form.html', {'form': form, 'is_edit': False})


@login_required
def property_edit(request, pk):
    prop = get_object_or_404(Property, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = PropertyForm(request.POST, instance=prop)
        if form.is_valid():
            form.save()
            images = request.FILES.getlist('images')
            for idx, img in enumerate(images[:10]):
                PropertyImage.objects.create(property=prop, image=img, is_primary=(not prop.images.exists() and idx == 0))
            messages.success(request, "Property updated successfully.")
            return redirect('dashboard:my_listings')
    else:
        form = PropertyForm(instance=prop)
    return render(request, 'properties/property_form.html', {'form': form, 'is_edit': True, 'property': prop})


@login_required
def property_delete(request, pk):
    prop = get_object_or_404(Property, pk=pk, owner=request.user)
    if request.method == 'POST':
        prop.delete()
        messages.success(request, "Property deleted.")
    return redirect('dashboard:my_listings')


@login_required
def property_toggle_status(request, pk):
    prop = get_object_or_404(Property, pk=pk, owner=request.user)
    if request.method == 'POST':
        prop.status = 'rented' if prop.status == 'available' else 'available'
        prop.save()
        messages.info(request, f"Property marked as {prop.get_status_display()}.")
    return redirect('dashboard:my_listings')
