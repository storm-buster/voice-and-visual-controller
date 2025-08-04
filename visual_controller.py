import cv2
import mediapipe as mp
import requests
import time
import math

# --- Configuration ---
NODEMCU_IP = "http://192.168.4.1"
WEBCAM_INDEX = 0  # 0 is usually the default webcam.

# --- OPTIMIZATIONS ---
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
MODEL_COMPLEXITY = 0 # 0 for lite model, 1 for full model

# --- MediaPipe Hand Tracking Setup ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    model_complexity=MODEL_COMPLEXITY,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

# --- Command Mapping ---
COMMAND_MAP = {
    0: "stop",
    1: "forward",
    2: "backward",
    3: "forward_left",
    4: "forward_right",
    5: "rotate"
}

def get_finger_count(hand_landmarks):
    """
    Counts the number of extended fingers based on landmark positions.
    Also detects a "thumb up" gesture for the rotate command.
    """
    if not hand_landmarks:
        return 0

    tip_ids = [4, 8, 12, 16, 20]
    landmarks = hand_landmarks.landmark
    
    # Thumb Detection
    thumb_tip = landmarks[tip_ids[0]]
    thumb_mcp = landmarks[tip_ids[0] - 2]
    is_thumb_up = thumb_tip.y < thumb_mcp.y
    
    # Finger Counting for the other four fingers
    fingers = []
    for i in range(1, 5):
        tip = landmarks[tip_ids[i]]
        pip = landmarks[tip_ids[i] - 2]
        if tip.y < pip.y:
            fingers.append(1)
        else:
            fingers.append(0)
    finger_count = sum(fingers)
    
    # Special Gesture Mapping
    if is_thumb_up and finger_count == 0:
        return 5 # Rotate command
    
    return finger_count

def send_command(command):
    """Sends a command to the NodeMCU, with error handling."""
    if not command:
        return
    try:
        url = f"{NODEMCU_IP}/cmd?c={command}"
        requests.get(url, timeout=1)
        print(f"Sent command: {command}")
    except requests.exceptions.RequestException as e:
        print(f"Error sending command: {e}")

# --- Main Application Loop ---
cap = cv2.VideoCapture(WEBCAM_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

last_command = None
last_command_time = 0
COMMAND_COOLDOWN = 0.3  # NEW: Reduced cooldown for more responsiveness
frame_counter = 0       # NEW: Counter for frame skipping

print("Starting Visual Controller (Optimized)... Show your hand to the camera.")
print("Commands: 1 finger=forward, 2=backward, 3=forward_left, 4=forward_right, Thumb Up=rotate, Fist=stop")

while cap.isOpened():
    success, image = cap.read()
    if not success:
        print("Failed to grab frame from webcam.")
        break

    frame_counter += 1
    
    # Flip the image horizontally for a selfie-view display
    image = cv2.flip(image, 1)
    
    current_command = "stop"

    # --- NEW: Process only every other frame ---
    if frame_counter % 2 == 0:
        # Convert the BGR image to RGB for MediaPipe
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # To improve performance, optionally mark the image as not writeable
        rgb_image.flags.writeable = False
        results = hands.process(rgb_image)
        rgb_image.flags.writeable = True

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                finger_count = get_finger_count(hand_landmarks)
                current_command = COMMAND_MAP.get(finger_count, "stop")

        # Send Command with Cooldown
        current_time = time.time()
        if current_command != last_command or (current_time - last_command_time > COMMAND_COOLDOWN):
            send_command(current_command)
            last_command = current_command
            last_command_time = current_time

    # Display the current command on the screen
    cv2.putText(image, f"Command: {last_command.upper() if last_command else 'STOP'}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2, cv2.LINE_AA)

    # Show the webcam feed
    cv2.imshow('Visual Robot Controller', image)

    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

# --- Cleanup ---
send_command("stop")
hands.close()
cap.release()
cv2.destroyAllWindows()
print("Visual controller stopped.")
