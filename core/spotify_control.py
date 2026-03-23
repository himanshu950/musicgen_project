import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

load_dotenv()

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope="user-read-playback-state user-modify-playback-state"
))

# 🔹 Check current playing track
def current_track():
    track = sp.current_playback()
    if track and track['is_playing']:
        print(f"🎵 Now Playing: {track['item']['name']} by {track['item']['artists'][0]['name']}")
    else:
        print("⏸️ No track currently playing.")

# 🔹 Pause playback
def pause_music():
    sp.pause_playback()
    print("⏸️ Music paused.")

# 🔹 Resume playback
def play_music():
    sp.start_playback()
    print("▶️ Music resumed.")

if __name__ == "__main__":
    current_track()
