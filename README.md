# Virtual Air Drum Kit

A virtual air drum kit application that uses a webcam and hand tracking to let you play the drums in the air!

## Features

- **Real-time hand tracking:** Uses MediaPipe to track your index fingers.
- **Virtual drum zones:** Visual zones mapped to the screen (Hi-Hat, Snare, Crash, Kick).
- **Audio playback:** Plays distinct drum sounds when a zone is "hit" using Pygame.
- **Visual feedback:** Drum boxes flash when hit for better interaction.

## Prerequisites

- Python 3.x
- A working webcam

## Installation

1. Clone or download this repository.
2. Ensure you have the required audio files in the `sounds` directory:
   - `sounds/hihat.wav`
   - `sounds/snare.wav`
   - `sounds/crash.wav`
   - `sounds/kick.wav`
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # On Windows use: venv\Scripts\activate
   # On macOS/Linux use: source venv/bin/activate
   ```
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python air_drum.py
   ```
2. Step back so the webcam can see your hands.
3. Move your index fingers into the designated screen zones (Hi-Hat, Snare, Crash, Kick) to trigger the sounds.
4. Press `q` to quit the application.

## Troubleshooting

- **No audio:** Ensure the `sounds` directory exists and contains the correct `.wav` files. Check the console for any "Warning: [file] not found" messages.
- **Webcam not detected:** Check if another application is using your webcam, or change the `cv2.VideoCapture(1)` index in `air_drum.py` to `0` if you only have one camera.
