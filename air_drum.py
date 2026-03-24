import cv2
import mediapipe as mp
import pygame
import os

def main():
    # 1. Initialize pygame mixer and configure channels for simultaneous playback
    pygame.mixer.init()
    pygame.mixer.set_num_channels(8)
    
    # 2. Setup Audio - Map sounds to placeholder filenames
    # Assumes a 'sounds' directory exists in the same folder as the script
    sounds_dir = 'sounds'
    sound_files = {
        'hihat': os.path.join(sounds_dir, 'hihat.wav'),
        'snare': os.path.join(sounds_dir, 'snare.wav'),
        'crash': os.path.join(sounds_dir, 'crash.wav'),
        'kick':  os.path.join(sounds_dir, 'kick.wav')
    }
    
    sounds = {}
    for name, filepath in sound_files.items():
        if os.path.exists(filepath):
            sounds[name] = pygame.mixer.Sound(filepath)
        else:
            print(f"Warning: {filepath} not found. Audio for '{name}' will not play.")
            sounds[name] = None

    # 3. Setup MediaPipe Hands
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    mp_drawing = mp.solutions.drawing_utils

    # 4. Initialize Webcam
    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Read a frame to get the video dimensions
    ret, frame = cap.read()
    if not ret:
        print("Error: Failed to grab initial frame.")
        return
    
    height, width, _ = frame.shape
    
    # Define Virtual Drum Zones mapped to specific screen quadrants
    # Format: 'name': {'rect': (xmin, ymin, xmax, ymax), 'color': (B, G, R), 'sound': SoundObject}
    drum_zones = {
        'hihat': {
            'rect': (int(width * 0.05), int(height * 0.1), int(width * 0.35), int(height * 0.4)),
            'color': (255, 0, 0),  # Blue
            'sound': sounds['hihat']
        },
        'snare': {
            'rect': (int(width * 0.05), int(height * 0.6), int(width * 0.35), int(height * 0.9)),
            'color': (0, 255, 0),  # Green
            'sound': sounds['snare']
        },
        'crash': {
            'rect': (int(width * 0.65), int(height * 0.1), int(width * 0.95), int(height * 0.4)),
            'color': (0, 0, 255),  # Red
            'sound': sounds['crash']
        },
        'kick': {
            'rect': (int(width * 0.65), int(height * 0.6), int(width * 0.95), int(height * 0.9)),
            'color': (0, 255, 255),  # Yellow
            'sound': sounds['kick']
        }
    }

    # State variables for debouncing
    # Keeps track of whether any finger is currently inside a given drum zone
    active_drums = {name: False for name in drum_zones.keys()}
    
    # Visual feedback: the number of UI frames to highlight the pad after a hit
    visual_feedback_frames = {name: 0 for name in drum_zones.keys()}

    print("Air Drum is running! Press 'q' to quit.")

    # 5. Main processing loop
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        # Flip the frame horizontally for a mirror effect, then convert to RGB for MediaPipe
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame and get hand landmarks
        result = hands.process(rgb_frame)
        
        # Extract Landmark 8 (Index Finger Tip) coordinates for all detected hands
        index_fingers = []
        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                # Draw landmarks on the frame for visualization
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                # Extract landmark 8 (index finger tip)
                landmark_8 = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                
                # Convert normalized coordinates back to pixel coordinates
                cx, cy = int(landmark_8.x * width), int(landmark_8.y * height)
                index_fingers.append((cx, cy))
                
                # Draw a distinct circle on the index finger tip
                cv2.circle(frame, (cx, cy), 10, (255, 0, 255), cv2.FILLED)

        # Draw drum zones and handle hit detection
        for name, data in drum_zones.items():
            x1, y1, x2, y2 = data['rect']
            color = data['color']
            
            # Check if any detected index finger is inside this drum zone
            finger_in_zone = False
            for (fx, fy) in index_fingers:
                if x1 <= fx <= x2 and y1 <= fy <= y2:
                    finger_in_zone = True
                    break
            
            # Debouncing Logic: Trigger sound only ONCE upon entering the box
            # The active_drums state prevents retriggering until the finger fully exits
            if finger_in_zone:
                if not active_drums[name]:
                    # Sound trigger event
                    if data['sound']:
                        data['sound'].play()
                    active_drums[name] = True
                    visual_feedback_frames[name] = 10  # Highlight pad for 10 frames
            else:
                active_drums[name] = False

            # Draw the visual bounding boxes on screen
            thickness = 2
            draw_color = color
            
            # Apply visual feedback if recently hit
            if visual_feedback_frames[name] > 0:
                thickness = 5  # Thicker border
                # Alternatively, invert or change colors to show a flash
                draw_color = (255, 255, 255) # Flash white
                visual_feedback_frames[name] -= 1
            
            # Draw the rectangle and label
            cv2.rectangle(frame, (x1, y1), (x2, y2), draw_color, thickness)
            cv2.putText(frame, name.upper(), (x1 + 10, y1 + 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, draw_color, 2)

        # Render the final frame
        cv2.imshow("Virtual Air Drum Kit", frame)

        # Break loop on 'q' press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # 6. Cleanup resources
    cap.release()
    cv2.destroyAllWindows()
    pygame.quit()

if __name__ == "__main__":
    main()
