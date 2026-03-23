import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .music_logic import analyze_mood
from .image_logic import analyze_image_mood
from .mood_suggestions import get_music_suggestion
from .models import MusicHistory, Profile
from .forms import UserUpdateForm, ProfileUpdateForm
import requests, time


# 🔥 Spotify Token Cache Engine
spotify_token_cache = {"access_token": None, "expires_at": 0}


def get_spotify_access_token():
    global spotify_token_cache

    if spotify_token_cache["access_token"] and time.time() < spotify_token_cache["expires_at"]:
        return spotify_token_cache["access_token"]

    data = {
        "grant_type": "client_credentials",
        "client_id": settings.SPOTIFY_CLIENT_ID,
        "client_secret": settings.SPOTIFY_CLIENT_SECRET
    }
    res = requests.post("https://accounts.spotify.com/api/token", data=data).json()
    access_token = res.get("access_token")
    exp = res.get("expires_in", 3600)
    spotify_token_cache["access_token"] = access_token
    spotify_token_cache["expires_at"] = time.time() + exp - 60
    return access_token


def get_spotify_tracks(mood, language="Hindi", singer=None):
    token = get_spotify_access_token()
    if not token:
        return []

    query = f"{language} {singer} {mood} songs" if singer else f"{language} {mood} songs"
    url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"q": query, "type": "track", "limit": 6}
    data = requests.get(url, headers=headers, params=params).json()

    tracks = data.get("tracks", {}).get("items", [])
    return [{
        "id": t["id"],
        "name": t["name"],
        "artist": t["artists"][0]["name"],
        "spotify_url": f"https://open.spotify.com/track/{t['id']}",
        "preview_url": t.get("preview_url")
    } for t in tracks]


# ⭐ Dashboard page (after login)
@login_required
def dashboard(request):
    recent = MusicHistory.objects.filter(user=request.user).order_by('-created_at')[:5]
    return render(request, "dashboard.html", {"recent": recent, "username": request.user.username})


# 🏠 HOME (Main Mood System)
@login_required
def home(request):
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        image = request.FILES.get("image")
        language = request.POST.get("language", "Hindi")
        singer = request.POST.get("singer", "").strip()

        if not text and not image:
            return render(request, "home.html", {"error": "Please write mood or upload image!"})

        result = analyze_image_mood(image) if image else analyze_mood(text)
        suggestion = get_music_suggestion(result["mood"])

        mood_map = {"happy": "happy.wav", "sad": "sad.wav", "angry": "angry.wav", "calm": "calm.wav"}
        audio_file = mood_map.get(result["mood"].lower(), "sample_music.wav")
        audio_url = f"/static/{audio_file}"

        spotify_tracks = get_spotify_tracks(result["mood"], language, singer)

        record = MusicHistory.objects.create(
            user=request.user,
            prompt=text if text else "Image Uploaded",
            mood=result["mood"],
            sentiment=result["sentiment"],
            suggestion=suggestion,
            audio_url=audio_url
        )

        # ⭐ Auto-save first Spotify recommended song to history
        if spotify_tracks:
            first = spotify_tracks[0]
            record.song_name = first["name"]
            record.song_artist = first["artist"]
            record.song_url = first["spotify_url"]
            record.save()

        return render(request, "home.html", {
            "mood": result["mood"],
            "sentiment": result["sentiment"],
            "suggestion": suggestion,
            "audio_url": audio_url,
            "spotify_tracks": spotify_tracks,
            "history_id": record.id,
            "username": request.user.username
        })

    return render(request, "home.html", {"username": request.user.username})


# 🔥 API for AJAX use (Analyze without full reload)
@require_http_methods(["POST"])
@login_required
def analyze_mood_view(request):
    text = request.POST.get("text", "").strip()
    language = request.POST.get("language", "Hindi")
    singer = request.POST.get("singer", "").strip()

    if not text:
        return JsonResponse({"error": "Please enter mood!"}, status=400)

    result = analyze_mood(text)
    suggestion = get_music_suggestion(result["mood"])

    mood_map = {"happy": "happy.wav", "sad": "sad.wav", "angry": "angry.wav", "calm": "calm.wav"}
    audio_file = mood_map.get(result["mood"].lower(), "sample_music.wav")
    audio_url = f"/static/{audio_file}"

    spotify_tracks = get_spotify_tracks(result["mood"], language, singer)

    record = MusicHistory.objects.create(
        user=request.user,
        prompt=text,
        mood=result["mood"],
        sentiment=result["sentiment"],
        suggestion=suggestion,
        audio_url=audio_url
    )

    # ⭐ Auto-save first Spotify recommended song to history
    if spotify_tracks:
        first = spotify_tracks[0]
        record.song_name = first["name"]
        record.song_artist = first["artist"]
        record.song_url = first["spotify_url"]
        record.save()

    return JsonResponse({
        "mood": result["mood"],
        "sentiment": result["sentiment"],
        "suggestion": suggestion,
        "audio_url": audio_url,
        "spotify_tracks": spotify_tracks,
        "share_url": f"/share/{record.id}/"
    })


# 📝 History
@login_required
def history_view(request):
    history = MusicHistory.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "history.html", {"history": history, "username": request.user.username})


@login_required
def delete_history(request, pk):
    get_object_or_404(MusicHistory, id=pk, user=request.user).delete()
    return redirect("/history/?deleted=true")


# 🌍 Share public music result
@login_required
def share_history(request, pk):
    item = get_object_or_404(MusicHistory, id=pk, user=request.user)
    return render(request, "share.html", {"item": item, "username": request.user.username})


# 👤 Profile
@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        u = UserUpdateForm(request.POST, instance=request.user)
        p = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if u.is_valid() and p.is_valid():
            u.save()
            p.save()
            return redirect("profile")

    u = UserUpdateForm(instance=request.user)
    p = ProfileUpdateForm(instance=profile)
    return render(request, "profile.html", {"u_form": u, "p_form": p, "username": request.user.username})


# 🔐 Register
@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "register.html", {"error": "Username already exists!"})

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect("dashboard")

    return render(request, "register.html")


# 🔑 Login
@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.method == "POST":
        u = request.POST.get("username")
        p = request.POST.get("password")
        user = authenticate(request, username=u, password=p)
        if user:
            login(request, user)
            return redirect("dashboard")
        return render(request, "login.html", {"error": "Invalid username or password!"})

    return render(request, "login.html")


# 🚪 Logout
def logout_view(request):
    logout(request)
    return redirect("login")
