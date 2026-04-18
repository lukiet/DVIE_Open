import cv2
from ultralytics import YOLO
from picamera2 import Picamera2
import os
import time
import random
import subprocess

# 1. Initialize the Brain
model = YOLO('yolo11n_ncnn_model')

# 2. Setup the Eyes
picam2 = Picamera2()
config = picam2.create_video_configuration(main={'format': 'BGR888', 'size': (640, 480)})
picam2.configure(config)
picam2.start()

# 3. Sentence Generator
def get_sentence(label, direction):
    phrases = {
        'person': [f"A person is on your {direction}.", f"Someone is to the {direction}."],
        'chair': [f"Chair detected on the {direction}.", f"Watch out, chair on your {direction}."],
        'door': [f"Doorway appearing on the {direction}.", f"Door to your {direction}."],
        'backpack': [f"Backpack on the floor, {direction} side.", f"Trip hazard on your {direction}."],
    }
    
    # If it's directly in the center, make it more urgent
    if direction == "center":
        return f"Warning! {label} directly in front of you."
    
    if label in phrases:
        return random.choice(phrases[label])
    return f"I see a {label} on your {direction}."

# 4. Voice Logic
def say(text):
    print(f"Docilis says: {text}")
    os.system(f'espeak -a 200 -s 170 "{text}" --stdout | aplay 2>/dev/null &')

# 5. Battery/Power Safety
def check_battery_safety():
    try:
        output = subprocess.check_output(['vcgencmd', 'get_throttled']).decode('utf-8')
        status_int = int(output.split('=')[1].strip(), 16)
        if status_int & 0x01: return "CRITICAL"
        elif status_int & 0x10000: return "WARNING"
        return "OK"
    except: return "OK"

# 6. Startup
say("Docilis engine active. Spatial guidance engaged.")

last_seen = ""
last_speech_time = 0
last_battery_check = 0
cooldown = 3 # Slightly shorter cooldown because direction changes matter

try:
    while True:
        frame = picam2.capture_array()
        results = model.predict(frame, conf=0.4, verbose=False)
        now = time.time()

        # Battery Check (Every 5 mins)
        if now - last_battery_check > 300:
            if check_battery_safety() == "CRITICAL":
                say("Battery critical. Connect power.")
            last_battery_check = now
        
        for r in results:
            annotated_frame = r.plot()
            cv2.imshow("AI4Sight - DVIE Spatial", annotated_frame)

            # SORT detections by size (height) so we process the CLOSEST objects first
            sorted_boxes = sorted(r.boxes, key=lambda b: (b.xyxy[0][3] - b.xyxy[0][1]), reverse=True)

            for box in sorted_boxes:
                label = model.names[int(box.cls[0])]
                
                try:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    obj_height = y2 - y1
                    obj_center_x = (x1 + x2) / 2
                    
                    # --- SPATIAL LOGIC ---
                    if obj_center_x < 213:
                        direction = "left"
                    elif obj_center_x > 426:
                        direction = "right"
                    else:
                        direction = "center"
                        
                    # --- PROXIMITY LOGIC ---
                    height_ratio = obj_height / 480 
                    is_immediate = height_ratio > 0.5
                except:
                    continue

                hazards = ['person', 'chair', 'bottle', 'backpack', 'cell phone', 'door']
                
                if label in hazards:
                    # Logic: Speak if object changed, direction changed, OR cooldown passed
                    current_id = f"{label}_{direction}"
                    if current_id != last_seen or (now - last_speech_time > cooldown):
                        
                        sentence = get_sentence(label, direction)
                        if is_immediate:
                            say(f"Stop! {sentence}")
                        else:
                            say(sentence)
                            
                        last_seen = current_id
                        last_speech_time = now
                        
                        # Only announce the single most important hazard per frame
                        break 

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except Exception as e:
    print(f"Error: {e}")
finally:
    picam2.stop()
    cv2.destroyAllWindows()
