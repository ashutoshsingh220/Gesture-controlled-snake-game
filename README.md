# Snaky Snaky

`Snaky Snaky` is a real-time hand-gesture-controlled Snake game built with **Python, Pygame, OpenCV, and MediaPipe Hands**.

Instead of using only keyboard input, the game tracks your **index finger direction through the webcam** and converts it into movement commands for the snake.

## Highlights

- Real-time **webcam-based gesture control**
- **Jungle-themed custom UI** for menu, gameplay, and game-over screens
- Smooth snake movement, growth, food spawning, and collision handling
- Persistent **best-score tracking**
- Slower starting pace with **gradual speed increase**
- Keyboard fallback controls for easy testing

## Tech Stack

- Python
- Pygame
- OpenCV
- MediaPipe Hands
- File Handling

## Controls

### Gesture Controls
- Point your index finger left: move left
- Point your index finger right: move right
- Point your index finger up: move up
- Point your index finger down: move down

### Keyboard Controls
- `Enter`: start game / try again
- `Arrow keys`: move snake
- `Space`: pause or resume
- `Esc`: exit or pause depending on screen

## How It Works

The webcam feed is processed with **MediaPipe Hands** to detect hand landmarks in real time.

The game reads the **angle of the index finger** and maps that direction to:
- `LEFT`
- `RIGHT`
- `UP`
- `DOWN`

This approach avoids the need for a custom trained gesture model while keeping the interaction fast and practical for gameplay.

## Project Structure

- `snake game.py`: main game loop, UI rendering, gameplay state, and menu flow
- `gesture_controller.py`: webcam capture, hand tracking, direction detection, and preview window
- `mediapipe_compat.py`: compatibility helper for MediaPipe imports
- `gesture_utils.py`: shared utility helpers
- `highscore.txt`: stores the best score between sessions
- `music/`: background and event audio files
- `photos/`: image assets from earlier visual iterations

## Installation

Create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate
pip install pygame opencv-python mediapipe
```

## Run the Game

```powershell
python "snake game.py"
```

## Resume-Ready Description

**Hand Gesture Controlled Snake Game | Python, Pygame, OpenCV, MediaPipe**

- Developed a real-time gesture-controlled Snake game using Python and Pygame with webcam-based index finger tracking.
- Integrated OpenCV and MediaPipe Hands to detect finger direction and convert it into responsive in-game movement.
- Designed a custom jungle-themed UI for the home screen, gameplay HUD, and game-over flow.
- Implemented persistent best-score tracking, audio integration, and progressive speed scaling for improved gameplay experience.

## Notes

- Good lighting improves gesture detection quality.
- If webcam preview feels slow, close other apps that may be using the camera.
- The repository also contains some older experimental AI-training files from an earlier pipeline, but the final playable version uses direct hand landmark tracking.
