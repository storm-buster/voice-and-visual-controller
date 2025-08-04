import pyaudio
import json
import requests
import re
# You can try installing webrtcvad again if you fixed the build tools,
# but this code will work without it.
# import webrtcvad 

from vosk import Model, KaldiRecognizer

# --- Configuration ---
# Use your best model for accuracy.
MODEL_NAME = "vosk-model-en-us-0.22" 
NODEMCU_IP = "http://192.168.4.1"

# --- Main Functions ---
def parse_command(text):
    """Parses text to find the desired command."""
    text = text.lower()

    # Combined commands first
    if "left" in text and ("forward" in text or "ahead" or "move" or "straight" or "go" in text): return "forward_left"
    if "right" in text and ("forward" in text or "ahead" or "move" or "straight" or "go" in text): return "forward_right"
    if "left" in text and ("backward" in text or "back"  in text): return "backward_left"
    if "right" in text and ("backward" in text or "back" in text): return "backward_right"
    
    # Simple commands
    if "forward" in text or "go" or "ahead" or "move" or "straight" in text: return "forward"
    if "backward" in text or "back" or "reverse" in text: return "backward"
    if "left" in text: return "left"
    if "right" in text: return "right"
    if "stop" in text: return "stop"
    
    # Special commands
    if "rotate" in text: return "rotate"
        
    return None # Return None if no valid command is found

# --- Initialization ---
try:
    model = Model(MODEL_NAME)
except Exception as e:
    print(f"Error loading model '{MODEL_NAME}'. Please check the folder name and location.")
    print(e)
    exit()

recognizer = KaldiRecognizer(model, 16000)
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=8000)

stream.start_stream()
print("🎤 Listening for new commands... (Ctrl+C to stop)")

# --- Main Loop ---
try:
    while True:
        data = stream.read(4000, exception_on_overflow=False)
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")

            if not text.strip():
                continue

            print(f"✅ You said: {text}")
            
            cmd = parse_command(text)
            
            if cmd:
                print(f"📦 Parsed command: '{cmd}'")
                try:
                    response = requests.get(f"{NODEMCU_IP}/cmd?c={cmd}", timeout=5) # Increased timeout for rotate
                    print(f"✅ Response: {response.text}")
                except requests.exceptions.RequestException as e:
                    print(f"❌ Error sending command: {e}")
            else:
                print("🤷 Command not understood.")

except KeyboardInterrupt:
    print("\n🛑 Stopped by user.")
finally:
    stream.stop_stream()
    stream.close()
    p.terminate()
    print("🎤 Microphone off.")