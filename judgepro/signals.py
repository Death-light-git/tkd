from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Profile

@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    if created:
        initials = ''.join([p[:1] for p in (instance.get_full_name() or instance.username).split()])[:4].upper()
        Profile.objects.create(user=instance, avatar_initials=initials)
