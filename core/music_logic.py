import random

def analyze_mood(text):
    text = text.lower()
    if any(word in text for word in ["happy", "joy", "excited", "good", "awesome"]):
        mood = "Happy"
        music_file = "/static/happy.wav"
    elif any(word in text for word in ["sad", "depressed", "cry", "lonely"]):
        mood = "Sad"
        music_file = "/static/sad.wav"
    elif any(word in text for word in ["calm", "peace", "relax", "cool"]):
        mood = "Calm"
        music_file = "/static/calm.wav"
    elif any(word in text for word in ["angry", "mad", "rage", "furious"]):
        mood = "Angry"
        music_file = "/static/angry.wav"
    else:
        mood = random.choice(["Chill", "Energetic", "Peaceful"])
        music_file = f"/static/{mood.lower()}.wav"

    sentiment = "Positive" if mood in ["Happy", "Chill", "Energetic"] else "Neutral"
    return {"mood": mood, "sentiment": sentiment, "music_file": music_file}
