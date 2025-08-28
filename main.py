import speech_recognition as sr
import webbrowser
import pyttsx3
import requests
from groq import Groq
from gtts import gTTS
import pygame
import os
import pyaudio   # ✅ Explicitly using PyAudio

# Initialize recognizer
recognizer = sr.Recognizer()

# 🔑 API Keys
newsapi = "ee747465d1284f25a5ceb0b77ba9a375"   # Your News API Key
groq_api = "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"  # Your Groq API Key

# ✅ Fixed Speak function (safe delete)
def speak(text):
    tts = gTTS(text)
    tts.save('temp.mp3')

    pygame.mixer.init()
    pygame.mixer.music.load('temp.mp3')
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    # ✅ Properly stop & quit mixer before deleting file
    pygame.mixer.music.stop()
    pygame.mixer.quit()

    if os.path.exists("temp.mp3"):
        os.remove("temp.mp3")

# Process AI command using Groq
def aiProcess(command):
    client = Groq(api_key=groq_api)

    completion = client.chat.completions.create(
        model="llama3-8b-8192",  # Groq model
        messages=[
            {"role": "system", "content": "You are a virtual assistant named Jarvis. Give short helpful answers."},
            {"role": "user", "content": command}
        ]
    )
    return completion.choices[0].message.content

# Handle user commands
def processCommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://google.com")
    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com")
    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in c.lower():
        webbrowser.open("https://linkedin.com")

    elif "news" in c.lower():
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            data = r.json()
            articles = data.get('articles', [])
            for article in articles[:5]:   # Read top 5 headlines
                speak(article['title'])
        else:
            speak("Sorry, I could not fetch the news.")

    else:
        output = aiProcess(c)
        speak(output)

# Main Program
if __name__ == "__main__":
    speak("Initializing Jarvis....")
    while True:
        try:
            print("recognizing...")
            with sr.Microphone() as source:
                print("Listening...")
                audio = recognizer.listen(source, timeout=2, phrase_time_limit=1)
            word = recognizer.recognize_google(audio)
            if word.lower() == "jarvis":
                speak("Yes?")
                with sr.Microphone() as source:
                    print("Jarvis Active...")
                    audio = recognizer.listen(source)
                    command = recognizer.recognize_google(audio)
                    processCommand(command)
        except Exception as e:
            print("Error: {0}".format(e))
