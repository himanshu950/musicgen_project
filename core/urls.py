from django.contrib import admin
from django.urls import path
from . import views
from .spotify_callback import spotify_login, spotify_callback as spotify_callback_view

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Main pages
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('history/', views.history_view, name='history'),
    path('history/delete/<int:pk>/', views.delete_history, name='delete_history'),

    # Share page
    path('share/<int:pk>/', views.share_history, name='share_history'),

    # Auth pages
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Profile
    path('profile/', views.profile_view, name='profile'),

    # AI Mood Analysis API
    path('analyze/', views.analyze_mood_view, name='analyze_mood'),   # ⭐ keep this only

    # Spotify Login System
    path('spotify-login/', spotify_login, name='spotify_login'),
    path('callback/', spotify_callback_view, name='spotify_callback'),
]
