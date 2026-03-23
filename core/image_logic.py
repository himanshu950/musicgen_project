import cv2
from deepface import DeepFace
import numpy as np
from django.core.files.uploadedfile import InMemoryUploadedFile
from io import BytesIO
from PIL import Image

# 🎭 Mood detection from image using DeepFace or fallback to color/tone detection
def analyze_image_mood(image_file: InMemoryUploadedFile):
    """Analyze emotion from uploaded image and return a mood label + sentiment."""

    try:
        # Convert InMemoryUploadedFile → OpenCV image
        image = Image.open(image_file)
        image = image.convert("RGB")
        img_array = np.array(image)
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

        # 🎯 Try DeepFace analysis (emotion detection)
        analysis = DeepFace.analyze(img_path=img_bgr, actions=['emotion'], enforce_detection=False)
        if isinstance(analysis, list):
            analysis = analysis[0]

        dominant_emotion = analysis.get("dominant_emotion", "neutral").lower()

        # 🎵 Map emotion → mood/sentiment
        emotion_map = {
            "happy": ("happy", "Positive vibes detected 😄"),
            "sad": ("sad", "Feeling low — time for a calm melody 💔"),
            "angry": ("angry", "You seem tense — soothing beats might help 😤"),
            "fear": ("calm", "A bit anxious — relaxing music could ease you 😌"),
            "surprise": ("happy", "Excited energy detected ⚡"),
            "neutral": ("calm", "Balanced mood — ambient tunes for peace 🎶")
        }

        mood, sentiment = emotion_map.get(dominant_emotion, ("calm", "Balanced mood detected."))

        return {
            "mood": mood,
            "sentiment": sentiment,
            "detected_emotion": dominant_emotion
        }

    except Exception as e:
        print("⚠️ DeepFace error:", e)

        # 🩶 Fallback — detect average brightness to guess mood
        try:
            image = Image.open(image_file).convert("L")
            img_array = np.array(image)
            brightness = np.mean(img_array)

            if brightness > 180:
                return {"mood": "happy", "sentiment": "Bright and cheerful image 🌞"}
            elif brightness < 60:
                return {"mood": "sad", "sentiment": "Dark image — maybe low energy 🌑"}
            else:
                return {"mood": "calm", "sentiment": "Balanced tones, peaceful vibes 🌤️"}

        except:
            return {"mood": "calm", "sentiment": "Could not detect mood from image."}
