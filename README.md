Voice and Gesture Controlled Robotic Car
This project is a multi-modal robotic car that can be controlled in two intuitive ways: through real-time voice commands and visual hand gestures. The system uses a distributed architecture where a laptop handles the heavy processing (speech recognition and computer vision), and a NodeMCU (ESP8266) on the robot handles the low-level motor control.

(You can replace this with a link to a GIF or video of your robot in action)

Features
Dual Control Modes: Seamlessly switch between voice and gesture control.

Offline Voice Recognition: Uses the Vosk API for fast, private, and offline speech-to-text. No internet connection required.

Real-Time Gesture Recognition: Uses Google's MediaPipe for high-performance hand tracking to interpret gestures from a standard webcam.

Self-Contained WiFi Network: The robot creates its own WiFi hotspot, allowing you to connect and control it anywhere, without needing an external router.

Wide Range of Commands: Supports complex movements beyond simple directions.

Supported Commands
Command

Voice Phrase

Hand Gesture

Forward

"forward"

1 Finger (Index)

Backward

"backward", "back"

2 Fingers (Index, Middle)

Sweep Left

"left"

-

Sweep Right

"right"

-

Forward-Left

"forward left"

3 Fingers

Forward-Right

"forward right"

4 Fingers

Backward-Left

"backward left"

-

Backward-Right

"backward right"

-

Rotate

"rotate"

Thumb Up

Stop

"stop"

Fist (0 Fingers)

System Architecture
The project uses a distributed architecture to keep the robot itself lightweight and low-cost.

Processing Unit (Laptop): Runs one of two Python scripts to capture and interpret user input (voice or gestures). It then sends a simple command string over WiFi.

Control Unit (Robot): The NodeMCU receives the command string via an HTTP request and directly controls the L298N motor drivers to execute the movement.

Hardware Requirements
1x NodeMCU (ESP8266)

2x L298N Motor Driver Modules

4x TT Gear Motors

1x 4-Wheel Drive Robot Chassis

3x 3.7V Li-ion Batteries (e.g., 18650)

1x LM2596 Buck Converter

Jumper Wires

A Laptop with a Webcam and Microphone

Software & Setup Instructions
Prerequisites
Arduino IDE

Python 3.11 (for the visual controller)

Python 3.13 (or your preferred version for the voice controller)

Step 1: ESP8266 (Robot) Setup
Configure Arduino IDE:

Go to File > Preferences.

In "Additional Board Manager URLs," add: http://arduino.esp8266.com/stable/package_esp8266com_index.json

Go to Tools > Board > Boards Manager, search for "esp8266", and install the package.

Select your board: Tools > Board > ESP8266 Boards > NodeMCU 1.0 (ESP-12E Module).

Upload the Code:

Open the robot_firmware/robot_firmware.ino file in the Arduino IDE.

Connect your NodeMCU to your computer.

Select the correct COM port under Tools > Port.

Click the "Upload" button.

Step 2: Python Controller (Laptop) Setup
This project requires two separate Python environments because the voice and gesture scripts have different version dependencies.

Clone the Repository:

git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name

Set up the Voice Controller Environment:

# Create the environment (using Python 3.13 or your preferred version)
python -m venv .venv_voice

# Activate it
# On Windows:
.\.venv_voice\Scripts\activate
# On macOS/Linux:
# source .venv_voice/bin/activate

# Install dependencies
pip install -r requirements_voice.txt

Set up the Visual Controller Environment:

# Create the environment (MUST use Python 3.11)
py -3.11 -m venv .venv_visual

# Activate it
# On Windows:
.\.venv_visual\Scripts\activate
# On macOS/Linux:
# source .venv_visual/bin/activate

# Install dependencies
pip install -r requirements_visual.txt

Download the Vosk Speech Model:

Download a voice model from the Vosk Models Page (the vosk-model-en-us-0.22 model is recommended for accuracy).

Unzip the file and place the model folder inside the voice_controller directory.

Make sure the folder name in the voice_listener.py script matches the name of your model folder.

How to Run the Robot
Power On the Robot: Connect the batteries to power on the robot. It will create a WiFi network named RobotCar_WiFi.

Connect Your Laptop: Connect your laptop to the RobotCar_WiFi network. The password is password123.

Choose Your Controller: Open a terminal in the project's root directory and choose one of the following options.

To Use Voice Control:
# Activate the voice environment
.\.venv_voice\Scripts\activate

# Run the script
python voice_controller/voice_listener.py

To Use Gesture Control:
# Activate the visual environment
.\.venv_visual\Scripts\activate

# Run the script
python visual_controller/visual_controller.py

Troubleshooting
mediapipe or webrtcvad fails to install: This is likely a Python version issue. The visual controller must use Python 3.11 or older. Ensure you have created the .venv_visual environment correctly with Python 3.11.

Webcam Lag (Visual Controller): The script is optimized to reduce lag by lowering the resolution and skipping frames. If it's still slow, ensure no other programs are using your webcam and that your laptop is not under heavy load.

Poor Voice Recognition: For best results, use a larger Vosk model and speak clearly near your microphone in a quiet environment.