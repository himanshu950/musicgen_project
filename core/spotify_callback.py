import os
import requests
from django.shortcuts import redirect
from django.http import JsonResponse
from django.utils import timezone

# ---------------------------------
# 🎵 Spotify Developer Credentials
# ---------------------------------
SPOTIFY_CLIENT_ID = "7206b66123b1490caa45a27683932895"
SPOTIFY_CLIENT_SECRET = "965d75ebfb7c4553b09fdc0008602c56"
SPOTIFY_REDIRECT_URI = "http://127.0.0.1:8000/callback/"


# -----------------------------
# Spotify Login Redirect
# -----------------------------
def spotify_login(request):
    """Redirect user to Spotify authorization page."""
    auth_url = (
        "https://accounts.spotify.com/authorize"
        "?client_id=" + SPOTIFY_CLIENT_ID +
        "&response_type=code"
        "&redirect_uri=" + SPOTIFY_REDIRECT_URI +
        "&scope=user-read-private user-read-email user-read-playback-state user-modify-playback-state"
    )
    return redirect(auth_url)


# -----------------------------
# Spotify Callback (Token Fetch)
# -----------------------------
def spotify_callback(request):
    """Handle Spotify callback and exchange code for access token."""
    code = request.GET.get("code")

    if not code:
        return JsonResponse({"error": "No code returned from Spotify"}, status=400)

    token_url = "https://accounts.spotify.com/api/token"
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": SPOTIFY_REDIRECT_URI,
        "client_id": SPOTIFY_CLIENT_ID,
        "client_secret": SPOTIFY_CLIENT_SECRET,
    }

    response = requests.post(token_url, data=payload)
    data = response.json()

    if "access_token" not in data:
        return JsonResponse({"error": "Failed to get token", "details": data}, status=400)

    # Save tokens in session
    request.session["spotify_access_token"] = data.get("access_token")
    request.session["spotify_refresh_token"] = data.get("refresh_token")
    request.session["spotify_token_expires"] = (
        timezone.now().timestamp() + data.get("expires_in", 3600)
    )

    return redirect("/")


# -----------------------------
# Auto Refresh Access Token
# -----------------------------
def get_spotify_access_token(request):
    """Automatically refresh Spotify access token when expired."""
    access_token = request.session.get("spotify_access_token")
    refresh_token = request.session.get("spotify_refresh_token")
    expires = request.session.get("spotify_token_expires", 0)

    if not refresh_token:
        return None

    # If token expired → refresh it
    if timezone.now().timestamp() > expires:
        token_url = "https://accounts.spotify.com/api/token"
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": SPOTIFY_CLIENT_ID,
            "client_secret": SPOTIFY_CLIENT_SECRET,
        }

        response = requests.post(token_url, data=payload)
        data = response.json()

        new_access = data.get("access_token")
        request.session["spotify_access_token"] = new_access
        request.session["spotify_token_expires"] = (
            timezone.now().timestamp() + data.get("expires_in", 3600)
        )

        access_token = new_access

    return access_token


# -----------------------------
# Get User Profile (optional)
# -----------------------------
def spotify_profile(request):
    """Fetch user's Spotify profile info."""
    access_token = get_spotify_access_token(request)
    if not access_token:
        return JsonResponse({"error": "Not authenticated"}, status=401)

    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get("https://api.spotify.com/v1/me", headers=headers)

    return JsonResponse(response.json(), safe=False)


# -----------------------------
# 🎶 Get Spotify Song Suggestion by Mood
# -----------------------------
def get_spotify_track_by_mood(request, mood="happy"):
    """Fetch a Spotify track based on detected mood."""
    access_token = get_spotify_access_token(request)
    if not access_token:
        return JsonResponse({"error": "Not authenticated with Spotify"}, status=401)

    headers = {"Authorization": f"Bearer {access_token}"}
    query = f"{mood} song"
    url = f"https://api.spotify.com/v1/search?q={query}&type=track&limit=1"

    response = requests.get(url, headers=headers)
    data = response.json()

    if "tracks" in data and data["tracks"]["items"]:
        track = data["tracks"]["items"][0]
        track_id = track["id"]
        track_name = track["name"]
        artist = track["artists"][0]["name"]
        spotify_url = track["external_urls"]["spotify"]

        # ⭐ NEW FOR PREVIEW + ALBUM IMAGE + DOWNLOAD SUPPORT
        preview_audio = track.get("preview_url")  # 30 sec MP3 preview
        album_image = track["album"]["images"][0]["url"] if track["album"]["images"] else None

        return JsonResponse({
            "track_id": track_id,
            "track_name": track_name,
            "artist": artist,
            "spotify_url": spotify_url,
            "preview_audio": preview_audio,   # ⭐ ADDED
            "album_image": album_image        # ⭐ ADDED
        })
    else:
        return JsonResponse({"error": "No track found for mood."}, status=404)
