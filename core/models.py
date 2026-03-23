from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


# 🎵 User’s mood analysis + history
class MusicHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prompt = models.TextField(blank=True, null=True)  # Text input (optional)
    image = models.ImageField(upload_to='uploaded_images/', blank=True, null=True)  # 🖼️ For uploaded image
    mood = models.CharField(max_length=50)
    sentiment = models.CharField(max_length=50)
    suggestion = models.TextField()
    audio_url = models.CharField(max_length=200, blank=True)

    # 🆕 Added fields
    language = models.CharField(max_length=50, blank=True, null=True)  # 🌍 Language user selected
    singer = models.CharField(max_length=100, blank=True, null=True)   # 🎤 Singer user selected

    # 🆕 new for Spotify song save
    song_name = models.CharField(max_length=255, null=True, blank=True)
    song_artist = models.CharField(max_length=255, null=True, blank=True)
    song_url = models.URLField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.mood} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"


# 🎧 Database-stored audio blob (for generated music)
class AudioBlob(models.Model):
    """Stores generated or uploaded audio files in DB."""
    filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100, default='audio/wav')
    data = models.BinaryField()  # Actual audio bytes
    size = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.filename


# 👤 User Profile model (for storing extra user details)
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='profile_images/', default='default.jpg')
    bio = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


# ⚙️ Automatically create/update user profile
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    instance.profile.save()
