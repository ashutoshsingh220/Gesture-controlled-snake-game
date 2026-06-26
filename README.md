# Snaky Snaky

`Snaky Snaky` is a gesture-controlled Snake game built with Python, Pygame, OpenCV, and MediaPipe.

The game uses your webcam to track your index finger in real time:
- point left to move left
- point right to move right
- point up to move up
- point down to move down

The project combines:
- classic Snake gameplay
- real-time computer vision hand tracking
- a custom jungle-style game UI
- audio, score tracking, and persistent highscores

## Features

- Real-time webcam-based finger control
- Keyboard fallback controls
- Smooth snake growth and food spawning
- Score and best-score tracking with file persistence
- Jungle-themed menu, gameplay, and game-over screens
- Slower starting speed with gradual speed increase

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
- `Space`: pause or resume during gameplay
- `Esc`: exit or pause depending on screen

## Project Structure

- `snake game.py`: main game loop, UI, gameplay, and state handling
- `gesture_controller.py`: webcam hand tracking and direction detection
- `mediapipe_compat.py`: MediaPipe import compatibility helper
- `highscore.txt`: persistent best-score storage
- `music/`: background and event audio
- `photos/`: legacy image assets used in earlier versions

## Installation

Create and activate a virtual environment, then install dependencies.

```powershell
python -m venv .venv
.venv\Scripts\Activate
pip install pygame opencv-python mediapipe
```

## Run the Game

```powershell
python "snake game.py"
```

## How It Works

The webcam feed is processed with MediaPipe Hands to detect hand landmarks.  
The app uses the direction of the index finger to infer movement commands and sends those commands into the Snake game loop.

This removes the need for a custom gesture dataset or a trained classifier while keeping the game responsive and practical to use.

## Resume Description

**Hand Gesture Controlled Snake Game | Python, Pygame, OpenCV, MediaPipe**

- Built a real-time gesture-controlled Snake game using Python and Pygame with webcam-based index finger tracking.
- Integrated OpenCV and MediaPipe Hands to detect finger direction and translate it into responsive in-game movement.
- Designed a custom jungle-themed user interface with menu, gameplay HUD, and game-over screens.
- Implemented score tracking, persistent best-score storage, audio integration, and progressive speed scaling.

## Notes

- Good lighting improves gesture tracking accuracy.
- If webcam preview feels slow, close background apps that are also using the camera.
- The folder also contains some older experimental AI-training scripts from an earlier pipeline, but the working game now uses direct hand landmark tracking instead of a trained gesture model.
