from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import FlatmateListing, FlatmatePreference
from .forms import FlatmateListingForm, FlatmatePreferenceForm
from apps.interactions.utils import record_listing_view
from apps.interactions.models import Favorite


def find_flatmates(request):
    tab = request.GET.get('tab', 'browse')
    if tab == 'my' and request.user.is_authenticated:
        qs = FlatmateListing.objects.filter(user=request.user).select_related('user', 'user__profile', 'preferences')
    else:
        tab = 'browse'
        qs = FlatmateListing.objects.filter(is_approved=True, status='active').select_related('user', 'user__profile', 'preferences')

    q = request.GET.get('q', '').strip()
    locality = request.GET.get('locality', '').strip()
    request_type = request.GET.get('request_type', '').strip()
    max_budget = request.GET.get('max_budget', '').strip()
    gender = request.GET.get('gender', '').strip()
    occupation = request.GET.get('occupation', '').strip()
    lifestyle = request.GET.get('lifestyle', '').strip()
    sort = request.GET.get('sort', 'newest')

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(locality__icontains=q))
    if locality:
        qs = qs.filter(locality__icontains=locality)
    if request_type in ('NEED_ROOMMATE', 'NEED_ROOM'):
        qs = qs.filter(request_type=request_type)
    if max_budget.isdigit():
        qs = qs.filter(budget_min__lte=int(max_budget))
    if gender:
        qs = qs.filter(preferences__gender_pref=gender)
    if occupation:
        qs = qs.filter(Q(user__profile__occupation=occupation) | Q(preferences__occupation_pref=occupation))
    if lifestyle:
        qs = qs.filter(preferences__lifestyle_tags__icontains=lifestyle)

    if sort == 'budget_low':
        qs = qs.order_by('budget_min')
    elif sort == 'budget_high':
        qs = qs.order_by('-budget_max')
    else:
        qs = qs.order_by('-created_at')

    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(Favorite.objects.filter(user=request.user, flatmate_listing__isnull=False).values_list('flatmate_listing_id', flat=True))

    return render(request, 'flatmates/find_flatmates.html', {
        'listings': qs,
        'tab': tab,
        'saved_ids': saved_ids,
        'filters': request.GET,
        'total_count': qs.count(),
    })


def flatmate_detail(request, pk):
    listing = get_object_or_404(FlatmateListing.objects.select_related('user', 'user__profile', 'preferences'), pk=pk)
    record_listing_view(request, flatmate_obj=listing)

    is_saved = False
    if request.user.is_authenticated:
        is_saved = Favorite.objects.filter(user=request.user, flatmate_listing=listing).exists()

    return render(request, 'flatmates/flatmate_detail.html', {
        'listing': listing,
        'is_saved': is_saved,
    })


@login_required
def flatmate_create(request):
    if request.method == 'POST':
        form = FlatmateListingForm(request.POST, request.FILES)
        pref_form = FlatmatePreferenceForm(request.POST)
        if form.is_valid() and pref_form.is_valid():
            listing = form.save(commit=False)
            listing.user = request.user
            listing.save()
            pref = pref_form.save(commit=False)
            pref.listing = listing
            pref.save()
            messages.success(request, "Your flatmate requirement has been published!")
            return redirect('flatmates:detail', pk=listing.pk)
    else:
        form = FlatmateListingForm(initial={'city': 'Indore', 'request_type': 'NEED_ROOMMATE'})
        pref_form = FlatmatePreferenceForm()
    return render(request, 'flatmates/flatmate_form.html', {'form': form, 'pref_form': pref_form, 'is_edit': False})


@login_required
def flatmate_edit(request, pk):
    listing = get_object_or_404(FlatmateListing, pk=pk, user=request.user)
    pref, _ = FlatmatePreference.objects.get_or_create(listing=listing)
    if request.method == 'POST':
        form = FlatmateListingForm(request.POST, request.FILES, instance=listing)
        pref_form = FlatmatePreferenceForm(request.POST, instance=pref)
        if form.is_valid() and pref_form.is_valid():
            form.save()
            pref_form.save()
            messages.success(request, "Requirement updated successfully.")
            return redirect('dashboard:my_requests')
    else:
        form = FlatmateListingForm(instance=listing)
        pref_form = FlatmatePreferenceForm(instance=pref)
    return render(request, 'flatmates/flatmate_form.html', {'form': form, 'pref_form': pref_form, 'is_edit': True, 'listing': listing})


@login_required
def flatmate_delete(request, pk):
    listing = get_object_or_404(FlatmateListing, pk=pk, user=request.user)
    if request.method == 'POST':
        listing.delete()
        messages.success(request, "Requirement deleted.")
    return redirect('dashboard:my_requests')


@login_required
def flatmate_toggle_status(request, pk):
    listing = get_object_or_404(FlatmateListing, pk=pk, user=request.user)
    if request.method == 'POST':
        listing.status = 'fulfilled' if listing.status == 'active' else 'active'
        listing.save()
        messages.info(request, f"Requirement marked as {listing.get_status_display()}.")
    return redirect('dashboard:my_requests')
