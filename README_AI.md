AI Notes
========

This file documents the older experimental AI-training pipeline that was explored earlier in the project.

The current working version of the game does **not** depend on:
- dataset collection
- model training
- TensorFlow inference

The active gameplay version now uses:
- OpenCV for webcam access
- MediaPipe Hands for landmark detection
- direct index-finger direction tracking for movement control

Legacy experimental files still present in the project:
- `collect_data.py`
- `train_model.py`
- `inference_test.py`
- `gesture_labels.py`
- `requirements-ai.txt`
- `data/`
- `models/`
- `outputs/`

These files can be kept for reference, but they are not required to run the final game.
