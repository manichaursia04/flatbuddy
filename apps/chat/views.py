from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from apps.accounts.models import CustomUser
from apps.interactions.models import BlockedUser, Notification
from .models import Conversation, Message

@login_required
def start_conversation(request, user_id):
    other_user = get_object_or_404(CustomUser, pk=user_id)
    if other_user == request.user:
        messages.info(request, "You cannot start a chat with yourself.")
        return redirect('dashboard:messages')

    if BlockedUser.objects.filter(blocker=other_user, blocked=request.user).exists():
        messages.error(request, "You cannot message this user.")
        return redirect(request.META.get('HTTP_REFERER', 'core:home'))

    conv = Conversation.objects.filter(participants=request.user).filter(participants=other_user).first()
    if not conv:
        conv = Conversation.objects.create()
        conv.participants.add(request.user, other_user)

    return redirect(f"/dashboard/messages/?c={conv.pk}")


@login_required
def send_message_http(request, conversation_id):
    conv = get_object_or_404(Conversation, pk=conversation_id, participants=request.user)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        image = request.FILES.get('image')
        if text or image:
            Message.objects.create(conversation=conv, sender=request.user, text=text, image=image)
            conv.updated_at = timezone.now()
            conv.save(update_fields=['updated_at'])
            other = conv.other_participant(request.user)
            if other:
                Notification.objects.create(
                    user=other,
                    title=f"New message from {request.user.display_name}",
                    message=text[:100] if text else "Sent an image",
                    link=f"/dashboard/messages/?c={conv.pk}",
                )
    return redirect(f"/dashboard/messages/?c={conv.pk}")
