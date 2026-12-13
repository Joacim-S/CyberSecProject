from django.contrib.auth.signals import user_login_failed
from django.dispatch import receiver
from django.utils import timezone
from .models import FailedLogin

@receiver(user_login_failed)
def log_failed_login(sender, credentials, request, **kwargs):
    FailedLogin.objects.create(
        time=timezone.now(),
        username=credentials['username']
    )
