from apps.interactions.models import Notification
from apps.chat.models import Message


def global_context(request):
    if request.user.is_authenticated:
        unread_notifications = Notification.objects.filter(user=request.user, is_read=False)[:6]
        unread_notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        unread_chat_count = Message.objects.filter(
            conversation__participants=request.user, is_read=False
        ).exclude(sender=request.user).count()
    else:
        unread_notifications = []
        unread_notif_count = 0
        unread_chat_count = 0

    return {
        'unread_notifications': unread_notifications,
        'unread_notif_count': unread_notif_count,
        'unread_chat_count': unread_chat_count,
    }
