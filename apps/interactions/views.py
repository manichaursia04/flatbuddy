from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from apps.properties.models import Property
from apps.flatmates.models import FlatmateListing
from apps.accounts.models import CustomUser
from .models import Favorite, Enquiry, Notification, Report, BlockedUser


@login_required
def toggle_favorite(request, item_type, pk):
    if item_type == 'property':
        obj = get_object_or_404(Property, pk=pk)
        fav, created = Favorite.objects.get_or_create(user=request.user, property=obj)
        if not created:
            fav.delete()
            saved = False
        else:
            saved = True
            if obj.owner != request.user and getattr(obj.owner.profile, 'notify_on_save', True):
                Notification.objects.create(
                    user=obj.owner,
                    title="Someone saved your property",
                    message=f"{request.user.display_name} saved '{obj.title}'.",
                    link=reverse('properties:detail', args=[obj.pk]),
                )
    else:
        obj = get_object_or_404(FlatmateListing, pk=pk)
        fav, created = Favorite.objects.get_or_create(user=request.user, flatmate_listing=obj)
        if not created:
            fav.delete()
            saved = False
        else:
            saved = True
            if obj.user != request.user and getattr(obj.user.profile, 'notify_on_save', True):
                Notification.objects.create(
                    user=obj.user,
                    title="Someone saved your flatmate post",
                    message=f"{request.user.display_name} saved '{obj.title}'.",
                    link=reverse('flatmates:detail', args=[obj.pk]),
                )

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'saved': saved})
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:saved'))


@login_required
def send_enquiry(request, item_type, pk):
    if request.method == 'POST':
        msg_text = request.POST.get('message', '').strip()
        if not msg_text:
            messages.error(request, "Please write a message for your enquiry.")
            return redirect(request.META.get('HTTP_REFERER', 'core:home'))

        if item_type == 'property':
            prop = get_object_or_404(Property, pk=pk)
            Enquiry.objects.create(sender=request.user, recipient=prop.owner, property=prop, message=msg_text)
            if prop.owner != request.user:
                Notification.objects.create(
                    user=prop.owner,
                    title="New Property Enquiry",
                    message=f"{request.user.display_name} enquired about '{prop.title}'.",
                    link=reverse('dashboard:enquiries'),
                )
        else:
            fm = get_object_or_404(FlatmateListing, pk=pk)
            Enquiry.objects.create(sender=request.user, recipient=fm.user, flatmate_listing=fm, message=msg_text)
            if fm.user != request.user:
                Notification.objects.create(
                    user=fm.user,
                    title="New Flatmate Response",
                    message=f"{request.user.display_name} responded to '{fm.title}'.",
                    link=reverse('dashboard:enquiries'),
                )
        messages.success(request, "Your enquiry has been sent!")
    return redirect(request.META.get('HTTP_REFERER', 'core:home'))


@login_required
def submit_report(request):
    if request.method == 'POST':
        reason = request.POST.get('reason', 'Inappropriate content')
        details = request.POST.get('details', '')
        prop_id = request.POST.get('property_id')
        fm_id = request.POST.get('flatmate_id')
        user_id = request.POST.get('reported_user_id')

        Report.objects.create(
            reporter=request.user,
            property_id=prop_id if prop_id else None,
            flatmate_listing_id=fm_id if fm_id else None,
            reported_user_id=user_id if user_id else None,
            reason=reason,
            details=details,
        )
        messages.warning(request, "Thank you. Your report has been submitted for admin review.")
    return redirect(request.META.get('HTTP_REFERER', 'core:home'))


@login_required
def block_user(request, user_id):
    target = get_object_or_404(CustomUser, pk=user_id)
    if target != request.user:
        BlockedUser.objects.get_or_create(blocker=request.user, blocked=target)
        messages.info(request, f"{target.display_name} has been blocked.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:messages'))


@login_required
def mark_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:overview'))
