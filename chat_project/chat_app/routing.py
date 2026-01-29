from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/chat_app/?$', consumers.ChatConsumer.as_asgi()),#r ue expressioreguliere
]

#bon ici c'est pour gere les routes websocket, c'est en fait pour que daphne sache a quel consumers envoiyer chaque connexion websokect

# Arrête et supprime l’ancien (si il existe)
#docker stop redis-chat || true
#docker rm redis-chat || true

# Lance un nouveau Redis propre
#docker run -d --name redis-chat -p 6379:6379 redis
#docker ps
#daphne -v 2 -b 0.0.0.0 -p 8000 chat_project.asgi:application

#tue le port 8000 avec:  sudo fuser -k 8000/tcp