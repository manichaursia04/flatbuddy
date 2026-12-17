from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from apps.accounts.models import CustomUser
from apps.accounts.forms import ProfileUpdateForm, SettingsForm
from apps.properties.models import Property
from apps.flatmates.models import FlatmateListing
from apps.interactions.models import ListingView, Enquiry, Favorite, Notification, Report
from apps.chat.models import Conversation, Message


@login_required
def overview(request):
    user = request.user
    my_props = Property.objects.filter(owner=user)
    my_reqs = FlatmateListing.objects.filter(user=user)
    saved_count = Favorite.objects.filter(user=user).count()
    unread_msgs = Message.objects.filter(conversation__participants=user, is_read=False).exclude(sender=user).count()
    total_views = ListingView.objects.filter(Q(property__owner=user) | Q(flatmate_listing__user=user)).count()
    total_enquiries = Enquiry.objects.filter(recipient=user).count()
    recent_activity = Notification.objects.filter(user=user)[:8]

    return render(request, 'dashboard/overview.html', {
        'props_count': my_props.count(),
        'reqs_count': my_reqs.count(),
        'saved_count': saved_count,
        'unread_msgs': unread_msgs,
        'total_views': total_views,
        'total_enquiries': total_enquiries,
        'recent_activity': recent_activity,
        'active_tab': 'overview',
    })


@login_required
def my_listings(request):
    properties = Property.objects.filter(owner=request.user).prefetch_related('images', 'views', 'enquiries')
    return render(request, 'dashboard/my_listings.html', {'properties': properties, 'active_tab': 'my_listings'})


@login_required
def my_requests(request):
    listings = FlatmateListing.objects.filter(user=request.user).select_related('preferences').prefetch_related('views', 'enquiries')
    return render(request, 'dashboard/my_requests.html', {'listings': listings, 'active_tab': 'my_requests'})


@login_required
def saved_items(request):
    saved_properties = Favorite.objects.filter(user=request.user, property__isnull=False).select_related('property').prefetch_related('property__images')
    saved_flatmates = Favorite.objects.filter(user=request.user, flatmate_listing__isnull=False).select_related('flatmate_listing', 'flatmate_listing__user', 'flatmate_listing__preferences')
    return render(request, 'dashboard/saved.html', {
        'saved_properties': saved_properties,
        'saved_flatmates': saved_flatmates,
        'active_tab': 'saved',
    })


@login_required
def messages_inbox(request):
    q = request.GET.get('q', '').strip()
    convs = Conversation.objects.filter(participants=request.user).prefetch_related('participants', 'messages')
    conv_list = []
    for c in convs:
        other = c.other_participant(request.user)
        if q and other and q.lower() not in other.display_name.lower():
            continue
        unread = c.messages.filter(is_read=False).exclude(sender=request.user).count()
        conv_list.append({'conv': c, 'other': other, 'last': c.last_message, 'unread': unread})

    active_id = request.GET.get('c')
    active_conv = None
    active_other = None
    chat_messages = []
    if active_id and active_id.isdigit():
        active_conv = Conversation.objects.filter(pk=int(active_id), participants=request.user).first()
    elif conv_list:
        active_conv = conv_list[0]['conv']

    if active_conv:
        active_other = active_conv.other_participant(request.user)
        active_conv.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
        chat_messages = active_conv.messages.select_related('sender').all()

    return render(request, 'dashboard/messages.html', {
        'conv_list': conv_list,
        'active_conv': active_conv,
        'active_other': active_other,
        'chat_messages': chat_messages,
        'search_q': q,
        'active_tab': 'messages',
    })


@login_required
def enquiries_view(request):
    received = Enquiry.objects.filter(recipient=request.user).select_related('sender', 'property', 'flatmate_listing')
    sent = Enquiry.objects.filter(sender=request.user).select_related('recipient', 'property', 'flatmate_listing')
    received.filter(is_read=False).update(is_read=True)
    return render(request, 'dashboard/enquiries.html', {
        'received_enquiries': received,
        'sent_enquiries': sent,
        'active_tab': 'enquiries',
    })


@login_required
def analytics_view(request):
    user = request.user
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    seven_days_ago = now - timedelta(days=7)

    user_views = ListingView.objects.filter(Q(property__owner=user) | Q(flatmate_listing__user=user))
    total_views = user_views.count()
    views_today = user_views.filter(viewed_at__gte=today_start).count()
    views_7d = user_views.filter(viewed_at__gte=seven_days_ago).count()
    total_enquiries = Enquiry.objects.filter(recipient=user).count()
    total_saves = Favorite.objects.filter(Q(property__owner=user) | Q(flatmate_listing__user=user)).count()

    top_properties = Property.objects.filter(owner=user).annotate(num_views=Count('views')).order_by('-num_views')[:5]
    top_flatmates = FlatmateListing.objects.filter(user=user).annotate(num_views=Count('views')).order_by('-num_views')[:5]

    return render(request, 'dashboard/analytics.html', {
        'total_views': total_views,
        'views_today': views_today,
        'views_7d': views_7d,
        'total_enquiries': total_enquiries,
        'total_saves': total_saves,
        'top_properties': top_properties,
        'top_flatmates': top_flatmates,
        'active_tab': 'analytics',
    })


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.email = form.cleaned_data['email']
            request.user.save()
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('dashboard:profile')
    else:
        form = ProfileUpdateForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
    return render(request, 'dashboard/profile.html', {'form': form, 'active_tab': 'profile'})


@login_required
def settings_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = SettingsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Account settings saved.")
            return redirect('dashboard:settings')
    else:
        form = SettingsForm(instance=profile)
    return render(request, 'dashboard/settings.html', {'form': form, 'active_tab': 'settings'})


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_staff_user)
def admin_dashboard(request):
    section = request.GET.get('section', 'overview')
    stats = {
        'users': CustomUser.objects.count(),
        'properties': Property.objects.count(),
        'flatmates': FlatmateListing.objects.count(),
        'views': ListingView.objects.count(),
        'reports': Report.objects.filter(status='open').count(),
        'pending': Property.objects.filter(is_approved=False).count() + FlatmateListing.objects.filter(is_approved=False).count(),
    }
    context = {
        'section': section,
        'stats': stats,
        'users_list': CustomUser.objects.select_related('profile').order_by('-date_joined')[:50],
        'properties_list': Property.objects.select_related('owner').order_by('-created_at')[:50],
        'flatmates_list': FlatmateListing.objects.select_related('user').order_by('-created_at')[:50],
        'reports_list': Report.objects.select_related('reporter', 'property', 'flatmate_listing', 'reported_user')[:50],
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@user_passes_test(is_staff_user)
def admin_action(request, action_type, pk):
    if request.method == 'POST':
        if action_type == 'toggle_user_active':
            u = get_object_or_404(CustomUser, pk=pk)
            if not u.is_superuser:
                u.is_active = not u.is_active
                u.save()
                messages.info(request, f"User {u.username} active status: {u.is_active}.")
        elif action_type == 'toggle_user_verify':
            u = get_object_or_404(CustomUser, pk=pk)
            u.is_verified = not u.is_verified
            u.save()
            messages.success(request, f"User {u.username} verified status: {u.is_verified}.")
        elif action_type == 'toggle_property_approve':
            p = get_object_or_404(Property, pk=pk)
            p.is_approved = not p.is_approved
            p.save()
            Notification.objects.create(
                user=p.owner,
                title="Property Approval Update",
                message=f"Your property '{p.title}' is now {'Approved' if p.is_approved else 'Pending/Hidden'}.",
            )
            messages.info(request, f"Property '{p.title}' approval updated.")
        elif action_type == 'delete_property':
            p = get_object_or_404(Property, pk=pk)
            p.delete()
            messages.warning(request, "Property removed by admin.")
        elif action_type == 'resolve_report':
            r = get_object_or_404(Report, pk=pk)
            r.status = 'resolved'
            r.save()
            messages.success(request, "Report marked as resolved.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:admin_dashboard'))
