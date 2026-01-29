import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chat_project.settings')
import django
django.setup()

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer
from asgiref.sync import sync_to_async

from .models import Message
from datetime import datetime


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'chat_global'
        self.channel_layer = get_channel_layer()

        # Ajoute au groupe
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        # Incrémente le compteur connectés
        await sync_to_async(self.increment_connected)()

        await self.accept()

        # Envoie le nombre de connectés à tout le monde
        await self.send_connected_count()

    async def disconnect(self, close_code):
        # Décrémente le compteur si un se deconnete
        await sync_to_async(self.decrement_connected)()

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

        # Envoie le nouveau nombre
        await self.send_connected_count()

    # Compteur manuel dans Redis
    def increment_connected(self):
        from django_redis import get_redis_connection
        r = get_redis_connection("default")
        r.incr("chat:connected_count")

    def decrement_connected(self):
        from django_redis import get_redis_connection
        r = get_redis_connection("default")
        r.decr("chat:connected_count")

    async def send_connected_count(self):
        from django_redis import get_redis_connection
        r = get_redis_connection("default")
        count = int(r.get("chat:connected_count") or 0)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'update_connected',
                'connected': count
            }
        )

    async def update_connected(self, event):
        await self.send(text_data=json.dumps({
            'type': 'update_connected',
            'connected': event['connected']
        }))

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        username = self.scope["user"].username if self.scope["user"].is_authenticated else "Anonyme"

        # Sauvegarde en base
        msg = await sync_to_async(Message.objects.create)(
            user=self.scope["user"] if self.scope["user"].is_authenticated else None,
            content=message,
            room=self.room_group_name
        )

        # Envoie avec timestamp formaté en chaîne
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': username,
                'timestamp': await sync_to_async(msg.timestamp.strftime)("%H:%M") # ← formaté ici
            }
        )

    async def chat_message(self, event: object) -> None:
        message = event['message']
        username = event['username']
        timestamp = event.get('timestamp', '')  # ← récupère la chaîne déjà formatée

        await self.send(text_data=json.dumps({
            'message': message,
            'username': username,
            'timestamp': timestamp
        }))