from django import forms
from django.contrib.auth.models import User
from .models import Profile

# ✏️ Form to update User basic info (username, email)
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']


# 🖼️ Form to update Profile info (image, bio, phone)
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image', 'bio', 'phone']
