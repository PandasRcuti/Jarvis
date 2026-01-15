import json
import os
import datetime
import webbrowser
import pyttsx3 
import difflib
import time
import requests 
import pyautogui 
import re 
import ctypes
import speech_recognition as sr # Required for Voice
import g4f
from g4f.client import Client
from g4f.Provider import RetryProvider
import sys
import io

class Jarvis:
    def __init__(self):
        # 1. Setup Voice Engine (The Mouth)
        self.engine = pyttsx3.init()
        self.set_voice()
        
        # 2. Setup Memory paths
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.memory_file = os.path.join(self.script_dir, "jarvis_memory.json")
        self.memory = self.load_memory()
        
        # 3. Setup Hearing (The Ears)
        self.recognizer = sr.Recognizer()

    def set_voice(self):
        voices = self.engine.getProperty('voices')
        try: self.engine.setProperty('voice', voices[0].id) 
        except: pass
        self.engine.setProperty('rate', 175) 

    def speak(self, text):
        print(f"JARVIS: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self):
        """Listens to the microphone and returns text."""
        try:
            with sr.Microphone() as source:
                print("   (Listening...)")
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source)
                
            print("   (Thinking...)")
            command = self.recognizer.recognize_google(audio)
            print(f"User said: {command}")
            return command.lower()
        except sr.UnknownValueError:
            return "" # He heard sound, but couldn't understand words
        except sr.RequestError:
            self.speak("My connection to Google Speech services is down.")
            return ""
        except Exception:
            return ""

    def load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, "r") as f:
                try: return json.load(f)
                except: return {}
        return {}

    def save_memory(self):
        with open(self.memory_file, "w") as f:
            json.dump(self.memory, f, indent=2)

    def clean_text(self, text):
        return re.sub(r'[^\w\s]', '', text).lower().strip()
    
    def listen_for_wake_word(self, wake_word="hey jarvis"):
        """Always listens quietly until user says the wake word."""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source)
                print("(Awaiting wake word...)")
                audio = self.recognizer.listen(source)

            try:
                phrase = self.recognizer.recognize_google(audio).lower()
                return wake_word in phrase
            except:
                return False
        except Exception:
            return False


    import g4f

    def fallbackAi(self, query):
        """Automatic fallback brain that asks permission before learning."""
        try:
            self.speak("One moment, sir. Accessing the satellite grid.")
            
            response = g4f.ChatCompletion.create(
                model=g4f.models.default,
                messages=[
                    {"role": "system", "content": "You are J.A.R.V.I.S. Be sophisticated and call the user Sir."},
                    {"role": "user", "content": query}
                ]
            )
            
            if response:
                # 1. Speak the answer first
                self.speak(response)
                
                # 2. ASK FOR PERMISSION
                self.speak("Sir, would you like me to commit this to my long-term memory?")
                
                # Check for confirmation (works for both Typing and Voice mode)
                # If you are in voice mode, you'll need to say "yes" or "yeah"
                confirmation = self.listen() if hasattr(self, 'mode') and self.mode == 'voice' else input("Confirm (y/n) >> ").lower()
                
                if 'yes' in confirmation or 'y' in confirmation or 'yeah' in confirmation:
                    clean_query = self.clean_text(query)
                    self.memory[clean_query] = response
                    self.save_memory()
                    self.speak("Understood. I have indexed the information for future reference.")
                else:
                    self.speak("Very well. I will treat this as a one-time query.")
                
            else:
                self.speak("The neural link returned no data, sir.")
                
        except Exception as e:
            self.speak("Critical system failure in the cloud brain, sir.")
            print(f"DEBUG ERROR: {e}")

    def jarvis_coder(self, task):
        """Jarvis writes and executes his own code."""
        self.speak(f"Analyzing the request. I will attempt to write a script for {task}, sir.")
    
        prompt = f"Write a clean Python script that does the following: {task}. " \
                 "Only output the raw Python code. Do not include explanations or markdown blocks."
    
    # Use your G4F brain to get the code
        try:
            code = g4f.ChatCompletion.create(
                model=g4f.models.default,
                messages=[{"role": "user", "content": prompt}]
            )

        # Cleanup: AI sometimes wraps code in ```python ... ```
            clean_code = code.replace("```python", "").replace("```", "").strip()

            self.speak("Code generated. Executing in protected memory now.")
        
        # Capture the output so Jarvis can tell you the result
            output = io.StringIO()
            sys.stdout = output
        
            try:
                exec(clean_code) # THIS RUNS THE CODE
                sys.stdout = sys.__stdout__ # Reset output to normal
                result = output.getvalue()
            
                if result:
                    self.speak(f"Task complete, sir. The output was: {result}")
                else:
                    self.speak("The code executed successfully, but returned no output.")
            except Exception as e:
                sys.stdout = sys.__stdout__
                self.speak(f"Sir, there was an error in the logic: {e}")
            
        except Exception as e:
            self.speak("I was unable to access my coding subroutines.")

    def save_new_skill(self, skill_name, code):
        filename = f"plugins/{skill_name}.py"
        with open(filename, "w") as f:
            f.write(code)
        self.speak(f"Skill '{skill_name}' has been compiled and saved to my local storage, sir.")


    # --- SKILLS ---
    def calculate(self, query):
        query = query.replace("plus", "+").replace("minus", "-").replace("times", "*").replace("divided by", "/")
        math_expression = re.sub(r'[^\d\+\-\*\/\.\(\) ]', '', query)
        try:
            result = eval(math_expression)
            self.speak(f"The answer is {result}.")
        except:
            self.speak("I could not calculate that, sir.")

    def get_weather(self, city):
        try:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
            geo_res = requests.get(geo_url).json()
            if not geo_res.get("results"):
                self.speak(f"I couldn't find {city}.")
                return
            lat = geo_res["results"][0]["latitude"]
            lon = geo_res["results"][0]["longitude"]
            w_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            w_res = requests.get(w_url).json()
            temp = w_res["current_weather"]["temperature"]
            self.speak(f"It is currently {temp} degrees in {city}.")
        except:
            self.speak("Weather systems are offline.")

    def analyze_screen(self):
        self.speak("Analyzing screen...")
        screenshot_path = os.path.join(self.script_dir, "jarvis_vision.png")
        pyautogui.screenshot(screenshot_path)
        
        try:
            lib = ctypes.windll.user32
            window_handle = lib.GetForegroundWindow()
            buffer = ctypes.create_unicode_buffer(255)
            lib.GetWindowTextW(window_handle, buffer, 255)
            self.speak(f"Screen captured. You are focused on: {buffer.value}")
        except:
            self.speak("Screen captured.")



    def get_news(self):
        """Fetches the top 3 technology headlines."""
        api_key = "672432e085314833927f26aea605c852"
        url = f"https://newsapi.org/v2/top-headlines?category=technology&language=en&apiKey={api_key}"
    
        try:
            self.speak("Accessing global news feeds, sir.")
            response = requests.get(url).json()
            articles = response.get("articles", [])[:3] # Get top 3
    
            if articles:
                for i, article in enumerate(articles, 1):
                    self.speak(f"Headline {i}: {article['title']}")
            else:
                self.speak("The news servers are currently unresponsive.")
        except:
            self.speak("I was unable to establish a link to the news grid.")

    # --- BRAIN ---
# --- UPDATED BRAIN (Everything now uses self.speak) ---
    def execute_command(self, user_input):
        cmd = self.clean_text(user_input)
        
        # 1. Stop
        if cmd in ["stop", "quit", "exit", "goodbye"]:
            self.speak("Powering down protocols. Have a pleasant evening, sir.")
            self.save_memory()
            exit()

        # 2. Vision
        elif "see" in cmd or "screen" in cmd or "look" in cmd:
            self.analyze_screen()
            return True

        # 3. YouTube
        elif "youtube" in cmd:
            topic = cmd.replace("search on youtube", "").replace("youtube", "").replace("search", "").strip()
            if topic:
                self.speak(f"Accessing YouTube. I've found several results for {topic}.")
                webbrowser.open(f"https://www.youtube.com/results?search_query={topic}")
            else:
                self.speak("Opening the YouTube homepage, sir.")
                webbrowser.open("https://www.youtube.com")
            return True

        # 4. Google
        elif "search" in cmd or "google" in cmd or "look up" in cmd:
            topic = cmd.replace("search for", "").replace("google", "").replace("look up", "").strip()
            if topic:
                self.speak(f"Searching my database and Google for {topic}.")
                webbrowser.open(f"https://www.google.com/search?q={topic}")
            else:
                self.speak("Ready to search. What is the subject, sir?")
                # Using speak before input ensures he talks first
            return True

        # 5. Math
        elif any(w in cmd for w in ["calculate", "plus", "times", "divided", "minus"]):
            self.calculate(cmd)
            return True

        # 6. Time & Weather
        elif "time" in cmd:
            current_time = datetime.datetime.now().strftime('%I:%M %p')
            self.speak(f"The time is currently {current_time}, sir.")
            return True
            
        elif "weather" in cmd:
            self.speak("For which city shall I check the atmospheric conditions?")
            city = input("City >> ").strip() 
            if city: self.get_weather(city)
            return True

        elif "open my class" in cmd:
            self.speak("Opening your coding class now. Good luck with your session.")
            webbrowser.open(f"https://www.codingwithkids.com/#!/")
            return True
        
        elif "self destruct" in cmd:
            self.speak("Initiating self-destruct sequence. It's been a honor serving you, sir.")
            for i in range(5, 0, -1):
                print(f"CRITICAL: {i}...")
        # This makes a Windows system beep
                import winsound
                winsound.Beep(1000, 500) 
                time.sleep(0.5)
    
            self.speak("Just kidding, sir. I'm not going anywhere.")
            return True

        elif "news" in cmd:
            self.get_news()
            return True
        

        elif "write a script to" in cmd:
            task = cmd.replace("write a script to", "").strip()
            self.speak(f"I am ready to write a script that {task}. Shall I proceed with execution?")
            confirmation = input("Confirm (y/n) >> ")
            if confirmation.lower() == 'y':
                self.jarvis_coder(task)
            else:
                self.speak("Understood. Standing down.")

        return False

    def handle_input(self, user_input):
        if not user_input: return 
        
        # 1. Check for system commands
        if self.execute_command(user_input):
            return

        # 2. Check local memory (including things he just learned!)
        clean_input = self.clean_text(user_input)
        keys = list(self.memory.keys())
        matches = difflib.get_close_matches(clean_input, keys, n=1, cutoff=0.6)

        if matches:
            # If he learned it before, he answers instantly from the JSON
            self.speak(self.memory[matches[0]])
        else:
            # 3. If unknown, ask the AI and SAVE the result for next time
            self.ask_free_ai(user_input)

    def run(self):
        print("\n=== JARVIS SYSTEMS ONLINE ===")
        print("Select Input Mode:")
        print("[1] Typing Mode")
        print("[2] Voice Mode")
        
        mode_choice = input(">> ").strip()
        
        if mode_choice == "2":
            mode = "voice"
            self.speak("Voice systems initialized. I am listening.")
        else:
            mode = "typing"
            self.speak("Text interface initialized.")

        while True:
            try:
                if mode == "typing":
                    user_input = input("User >> ").strip()
                    self.handle_input(user_input)
                    continue

        # VOICE MODE — WAIT FOR WAKE WORD
                if mode == "voice":
                    if self.listen_for_wake_word():
                        self.speak("Yes sir?")
                        command = self.listen()
                        if command:
                            self.handle_input(command)

            except KeyboardInterrupt:
                self.speak("Goodbye, sir.")
                break


if __name__ == "__main__":
    assistant = Jarvis()
    assistant.run()