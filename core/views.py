from django.shortcuts import render
from .music_logic import analyze_mood
from django.templatetags.static import static

def home(request):
    result = None
    if request.method == 'POST':
        text = request.POST.get('text', '')
        result = analyze_mood(text)
        result['text'] = text
        # Fix for static URL
        result['music_url'] = static(result['music_file'].replace('/static/', ''))
    return render(request, 'home.html', {'result': result})
