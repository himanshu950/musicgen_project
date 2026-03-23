def analyze_mood(text):
    text = text.lower()
    if any(word in text for word in ['sad', 'depressed', 'cry']):
        mood = 'sad'
    elif any(word in text for word in ['happy', 'joy', 'excited']):
        mood = 'happy'
    elif any(word in text for word in ['angry', 'mad', 'furious']):
        mood = 'angry'
    else:
        mood = 'calm'

    sentiment = 'Positive' if mood in ['happy', 'calm'] else 'Negative'
    music_file = f"/static/{mood}.wav"

    return {'mood': mood, 'sentiment': sentiment, 'music_file': music_file}
