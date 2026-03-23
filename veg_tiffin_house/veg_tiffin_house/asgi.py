import os

from django.core.asgi import get_asgi_application


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "veg_tiffin_house.settings")

application = get_asgi_application()
