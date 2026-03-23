from django.shortcuts import redirect
from django.conf import settings
import urllib.parse

def spotify_login(request):
    client_id = "7206b66123b149caa45a27683932895"
    redirect_uri = "http://127.0.0.1:8000/callback/"
    scope = "user-read-playback-state user-modify-playback-state"
    auth_url = (
        "https://accounts.spotify.com/authorize?"
        f"client_id={client_id}&response_type=code&redirect_uri={urllib.parse.quote(redirect_uri)}&scope={scope}"
    )
    return redirect(auth_url)
