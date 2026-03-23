import random

MOOD_TO_MUSIC = {
    "joy": [
        "Add upbeat drums or guitar 🎸",
        "Try an energetic dance track 💃",
        "Use pop or EDM elements for happy vibes ✨"
    ],
    "sadness": [
        "Try a slow piano melody 🎹",
        "Add violin or lo-fi beats 🎻",
        "Generate a soft emotional tone 💙"
    ],
    "anger": [
        "Use strong beats or rock guitar 🎸",
        "Try trap-style bass 🔥",
        "Add aggressive rhythm for intensity ⚡"
    ],
    "calm": [
        "Generate ambient or chillhop music 🌙",
        "Try soft acoustic tones 🎧",
        "Add flute or soft synth pads 🍃"
    ],
}

def get_music_suggestion(mood):
    mood = mood.lower()
    if mood in MOOD_TO_MUSIC:
        return random.choice(MOOD_TO_MUSIC[mood])
    else:
        return "Try a balanced instrumental track 🎵"
