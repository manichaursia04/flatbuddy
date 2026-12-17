import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
from .models import Conversation, Message
from apps.interactions.models import Notification


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope.get('user')
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f"chat_{self.conversation_id}"

        if not self.user or not self.user.is_authenticated:
            await self.close()
            return

        is_member = await self.is_participant(self.conversation_id, self.user.id)
        if not is_member:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.set_online(self.user.id, True)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        if self.user and self.user.is_authenticated:
            await self.set_online(self.user.id, False)

    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type', 'message')

        if msg_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {'type': 'typing_event', 'sender_id': self.user.id, 'sender_name': self.user.display_name}
            )
            return

        text = data.get('message', '').strip()
        if not text:
            return

        saved = await self.save_message(self.conversation_id, self.user.id, text)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': saved['text'],
                'sender_id': self.user.id,
                'sender_name': self.user.display_name,
                'timestamp': saved['timestamp'],
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message'],
            'sender_id': event['sender_id'],
            'sender_name': event['sender_name'],
            'timestamp': event['timestamp'],
        }))

    async def typing_event(self, event):
        if event['sender_id'] != self.user.id:
            await self.send(text_data=json.dumps({
                'type': 'typing',
                'sender_name': event['sender_name'],
            }))

    @database_sync_to_async
    def is_participant(self, conv_id, user_id):
        return Conversation.objects.filter(pk=conv_id, participants__id=user_id).exists()

    @database_sync_to_async
    def set_online(self, user_id, status):
        from apps.accounts.models import CustomUser
        CustomUser.objects.filter(pk=user_id).update(is_online=status)

    @database_sync_to_async
    def save_message(self, conv_id, user_id, text):
        conv = Conversation.objects.get(pk=conv_id)
        msg = Message.objects.create(conversation=conv, sender_id=user_id, text=text)
        conv.updated_at = timezone.now()
        conv.save(update_fields=['updated_at'])
        other = conv.participants.exclude(pk=user_id).first()
        if other:
            Notification.objects.create(
                user=other,
                title=f"New message from {msg.sender.display_name}",
                message=text[:100],
                link=f"/dashboard/messages/?c={conv.pk}",
            )
        return {'text': msg.text, 'timestamp': msg.created_at.strftime('%I:%M %p')}
