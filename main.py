import datetime
import os
import sys
import pyautogui
import time
import webbrowser
import pyttsx3 #tts 
import speech_recognition as sr 
def initialize_engine():
    engine = pyttsx3.init("sapi5")
    voices = engine.getProperty('voices')  # ✅ Corrected method name
    engine.setProperty('voice', voices[0].id)
    rate = engine.getProperty('rate')
    engine.setProperty('rate', rate-50)
    volume = engine.getProperty('volume')
    engine.setProperty('volume', volume+0.25)
    return engine

def speak(text):
    engine = initialize_engine()
    engine.say(text)
    engine.runAndWait()

def command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening......", end="", flush=True)
        r.pause_threshold=1.0
        r.phrase_threshold=0.3
        r.sample_rate = 48000
        r.dynamic_energy_threshold=True
        r.operation_timeout=5
        r.non_speaking_duration=0.5
        r.dynamic_energy_adjustment=2
        r.energy_threshold=4000
        r.phrase_time_limit = 10
        #print(sr.Microphone.list_microphone_names())
        audio = r.listen(source)
    try:
        print("\r", end="", flush=True)
        print("recognizing..." , end="", flush=True)
        query = r.recognize_google(audio, language='en-in')
        print("\r", end="", flush=True)
        print(f"user said : {query}\n")
    except Exception as e:
        print("say that again please")
        return "none"
    return query

def cal_day():
    day = datetime.datetime.today().weekday()+1
    day_dict={
        1:"Monday",
        2:"Tuesday",
        3:"Wednesday",
        4:"Thursday",
        5:"Friday",
        6:"Saturday",
        7:"Sunday"
    }
    if day in day_dict.keys():
        day_of_week = day_dict[day]
        speak("today is")
        speak(day_of_week)
        print(day_of_week)
    return day_of_week

def wishMe():
    hour = int(datetime.datetime.now().hour)
    t = time.strftime("%I:%M:%p")
    day = cal_day()

    if(hour>=0) and (hour<=12) and ('AM' in t):
        speak(f"good morning aman, it's {day} and the time is {t}")
    elif(hour>=12) and (hour<=16) and ('pm' in t):
        speak(f"good afternoon aman, it's {day} and the time is {t}")
    else:
        speak(f"good evening aman, it's {day} and the time is {t}")

def social_media(command):
    if'facebook' in command:
        speak("opening facebook")
        webbrowser.open("https://www.facebook.com/")
    elif'whatsapp' in command:
        speak("opening Whatsapp")
        webbrowser.open("https://web.whatsapp.com/")
    elif 'discord' in command:
        speak("opening discord server")
        webbrowser.open("https://discord.com/")
    elif'instagram' in command:
        speak("opening instagram")
        webbrowser.open("https://www.instagram.com/")
    else:
        speak("no result found")

def schedule():
    day = cal_day().lower()
    speak("your today's schedule is")
    week = {
    "monday": "boss, from 9 am to 10 am you have algorithm class , from 10am to 11am DSA classs",
    "tuesday": "boss, from 9 am to 10 am you have web development , from 10am to 11am operating system classs",
    "wednesday": "boss, morning session is free ,  and from 1 pm to 2:30pm you have IOT classs",
    "thursday": "boss, today you have presentation class , from 1 pm to 2 pm Lab classs",
    "friday": "boss, from 9 am to 10 am you have yoga class , from 10am to 12 pm sports classs",
    "saturday": "boss, from 9 schedule to 10:30 am you have to take junior class of your subject , from 11am to 12 pm cooking classs",
    "sunday": "boss, today is holiday hurray let's enjoy and play games , but don't forget to rest"
    }
    if day in week.keys():
        speak(week[day])

def openApp(command):
    if"calculator" in command:
        speak("opening calculator")
        os.startfile('c:\\Windows\\System32\\calc')
    elif"notepad" in command:
        speak("opening notepad")
        os.startfile('c:\\Windows\\System32\\notepad')
    #elif"" in command:
        #speak("opening camera")
       #os.startfile('C:\Program Files\WindowsCamera.exe')
    elif"recycle bin" in command:
        speak("opening recycle bin")
        os.startfile('c:\\Recycle Bin')

def closeApp(command):
    if"calculator" in command:
        speak("closing calculator")
        os.system('taskkill /f /im calc')
    elif"notepad" in command:
        speak("closing notepad")
        os.system('taskkill /f /im notepad')
    elif"camera" in command:
        speak("closing camera")
        os.system('taskkill /f /im camera')

def browsing(query):
    if 'google' in query:
        speak("opening google")
        speak("what should i search for you on google..")
        s = str(command().lower()).replace("%20","+")
        webbrowser.open(f"https://www.google.com/search?q={s}")
    elif 'edge' in query:
        speak("opening your microsoft edge")
        os.startfile("C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe")

if __name__ == "__main__":
    # wishMe()  # Optionally call to greet the user at the start
    while True:
        query = command().lower()  # Using voice command instead of input()
        print(f"User said: {query}")
        
        if ('facebook' in query) or ('discord' in query) or ('whatsapp' in query) or ('instagram' in query):
            social_media(query)
        elif ("university time table" in query) or ("schedule" in query):
            schedule()
        elif("volume up" in query) or ("increase volume" in query):
            pyautogui.press("volumeup")
            speak("volume increased")
        elif("volume down" in query) or ("decrease volume" in query):
            pyautogui.press("volumedown")
            speak("volume decreased")
        elif("volume mute" in query) or ("mute volume" in query):
            pyautogui.press("volumemute")
            speak("volume muted")
        elif("volume unmute" in query) or ("unmute volume" in query):
            pyautogui.press("volumeunmute")
            speak("volume unmuted")
        elif ("open calculator" in query) or ("open notepad" in query) or ("open camera" in query) or ("open recycle bin" in query):
            openApp(query)
        elif ("close calculator" in query) or ("close notepad" in query) or ("close camera" in query):
            closeApp(query)
        elif("open google" in query) or ("open edge" in query):
            browsing(query)

        elif "exit" in query:
            speak("Goodbye!")
            sys.exit()  # Exit the program after saying goodbye
