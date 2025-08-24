from codeop import CommandCompiler
import os                                # Built-in module to read env variables like API keys, file paths, etc.
import speech_recognition as sr          # Library to capture mic audio and convert speech -> text (STT).
import requests                          # HTTP library (not used in this code; safe to remove).
from dotenv import load_dotenv           # Loads variables from a .env file into environment.
from elevenlabs import ElevenLabs, play  # ElevenLabs SDK: TTS client + a helper to play audio.

# Load API key from env
load_dotenv("Config/Secrates.env")       # Read key=value pairs from this file and put them into the environment.
api_key = os.getenv("ELEVENLABS_API_KEY")# Pull the specific key from the environment. Must match the name in your .env.

# Init ElevenLabs client
client = ElevenLabs(api_key=api_key)     # Create a client object so we can call ElevenLabs TTS.

# Initialize recognizer
recognizer = sr.Recognizer()             # "Brain" for listening and recognizing speech.
mic = sr.Microphone()                    # Selects default system microphone as the audio source.



# -------- SPEECH LISTENING FUNCTION --------
def control_relay(relay, state): 
    """Function to control a relay connected to ESP32.""" 
    url = f"http://{YOUR ESP32 IP ADDRESS }/control?relay={relay}&state={state}" 
    try: 
        response = requests.get(url) 
        if response.status_code == 200: 
            speak(f"Relay {relay} turned {state} successfully.") 
        else: 
            speak(f"Failed to control relay {relay}. Status code: {response.status_code}") 
    except requests.exceptions.RequestException as e: 
        speak(f"Error communicating with ESP32: {e}")

def listen_command():
    """Capture voice and convert to text"""      # Docstring: short description of what the function does.
    with mic as source:                          # Open mic and ensure it’s properly released after use.
        print("🎙️ Listening...")                # Let the user know listening started.
        recognizer.adjust_for_ambient_noise(     # Auto-calibrate for background noise to set energy threshold.
            source, duration=0.5
        )
        audio = recognizer.listen(source)        # Actually record your voice until pause/end of speech.

    try:
        command = recognizer.recognize_google(   # Send audio to Google’s free STT (needs internet).
            audio
        )  # using Google STT
        print(f"🗣️ You said: {command}")        # Print raw text for debugging.
        return command.lower()                   # Normalize to lowercase for easy keyword checks.
    except sr.UnknownValueError:                 # Triggered when speech was heard but not understood.
        print("⚠️ Could not understand audio")
        return ""                                # Return empty string to indicate “nothing recognized”.
    except sr.RequestError as e:                 # Triggered when STT service/network fails.
        print(f"⚠️ STT error: {e}")
        return ""                                # Return empty string so main loop can continue safely.

# -------- SPEAKING (TTS) FUNCTION --------
def speak(text):
    audio = client.text_to_speech.convert(       # Ask ElevenLabs to turn text into speech audio.
        voice_id="IKne3meq5aSn9XLyUdCD",         # Voice ID for “Charlie”. Keep or swap with your own voice ID.
        model_id="eleven_monolingual_v1",        # TTS model to use.
        text=text,                                # The message you want Jarvis to say.
        voice_settings={                          # Fine-tuning of the voice.
            "stability": 0.35,                    # Lower = more expressive, less steady.
            "similarity_boost": 0.75,             # How closely it matches the target voice’s tone.
            "speaking_rate": 1.25                 # >1.0 = faster speech; <1.0 = slower.
        }
    )
    play(audio)    
def handle_appliance_command(command): 
    """Function to handle appliance commands.""" 
    command = command.lower() 
  
    if "turn on" in command: 
        if "light" in command: 
            control_relay(1, "on")   
            speak("Turning on the light.") 
  
        elif "fan" in command: 
            control_relay(2, "on")   
            speak("Turning on the fan.") 
  
        elif "heater" in command: 
            control_relay(3, "on")   
            speak("Turning on the heater.") 
  
        elif "ac" in command: 
            control_relay(4, "on")   
            speak("Turning on the AC.") 
  
        elif "tv" in command: 
            control_relay(5, "on")   
            speak("Turning on the TV.") 
  
        elif "lamp" in command: 
            control_relay(6, "on")   
            speak("Turning on the lamp.") 
  
        elif "charger" in command: 
            control_relay(7, "on")   
            speak("Turning on the charger.") 
  
        elif "fridge" in command: 
            control_relay(8, "on")   
            speak("Turning on the fridge.") 
  
    elif "turn off" in command: 
        if "light" in command: 
            control_relay(1, "off")   
            speak("Turning off the light.") 
  
        elif "fan" in command: 
            control_relay(2, "off")   
            speak("Turning off the fan.") 
  
        elif "heater" in command: 
            control_relay(3, "off")   
            speak("Turning off the heater.") 
  
        elif "ac" in command: 
            control_relay(4, "off")   
            speak("Turning off the AC.") 
  
        elif "tv" in command: 
            control_relay(5, "off")   
            speak("Turning off the TV.") 
  
        elif "lamp" in command: 
            control_relay(6, "off")   
            speak("Turning off the lamp.") 
  
        elif "charger" in command: 
            control_relay(7, "off")   
            speak("Turning off the charger.") 
  
        elif "fridge" in command: 
            control_relay(8, "off")   
            speak("Turning off the fridge.")

# -------- MAIN PROGRAM ENTRY --------
if __name__ == "__main__":                        # Runs this block only when you execute this file directly.
      # Startup greeting via TTS.

    while True:  
        print("wating for wake up commadn !")                                 # Infinite loop: keep listening until you say "exit/quit".
        query = listen_command()
        if query and ("jarvis wake up" in query.lower() or "wake up jarvis" in query.lower()):
            speak("i am awake sir")
            while True:
                query=listen_command()             # Get a string (possibly empty) from microphone.
                if query:
                    command=query.lower().strip()
                    if "exit" in command or "quit" in command:   # If you said exit/quit anywhere in the sentence…
                        speak("Shutting down sir. Goodbye.")     # Say goodbye…
                        break                                    # …and stop the loop/program.
                    elif "time" in command:                      # If you said the word "time"…
                        import datetime                          # Import here (works fine; can also move to top).
                        now = datetime.datetime.now().strftime("%I:%M %p")  # Format like "07:42 PM".
                        speak(f"Sir, the time is {now}")         # Speak the current time.
                    elif "your name" in command:                 # If you asked the assistant’s name…
                        speak("I am Jarvis, your personal assistant.")
                    elif "hello" in command:                     # If you said hello…
                        speak("Hello sir, how are you today?")
                    # Check for appliance control commands
                    elif any(word in command for word in ["turn on", "turn off", "light", "fan", "heater", "ac", "tv", "lamp", "charger", "fridge"]):
                        handle_appliance_command(command)
                    # If none of the above matched and we DID hear something (non-empty string)…
                    elif command.strip() != "":                  
                        speak("Sorry sir, I did not understand that.")  # Fallback response.
                    # Note: If command == "" (nothing recognized), we just loop again silently.
        elif "exit" in query or "quit" in query:   # If you said exit/quit anywhere in the sentence…
            speak("Shutting down sir. Goodbye.")     # Say goodbye…
            break 