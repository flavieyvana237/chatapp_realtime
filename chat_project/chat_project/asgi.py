# chat_project/asgi.py

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

from chat_app import routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chat_project.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            routing.websocket_urlpatterns  # ← plus de 'chat.'
        )
    ),
})

#bon ici le fichier asig permet en gros de creer des routes qui vont gerer les requetes http et active l'authentification sur les web sockets
#il permet de savoir qui est connecte