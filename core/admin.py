from django.contrib import admin
from django.contrib.auth.models import User
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone']

# 🔧 Create missing profiles automatically for existing users
for user in User.objects.all():
    Profile.objects.get_or_create(user=user)
