import csv
import os
from collections import Counter

import cv2

from gesture_labels import GESTURE_LABELS
from gesture_utils import normalize_landmarks
from mediapipe_compat import get_mediapipe_hands_modules


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATASET_PATH = os.path.join(DATA_DIR, "gesture_dataset.csv")
FEATURE_COUNT = 63


def ensure_dataset_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATASET_PATH):
        with open(DATASET_PATH, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            header = ["label"]
            for idx in range(FEATURE_COUNT):
                header.append(f"f_{idx}")
            writer.writerow(header)


def append_sample(label, features):
    with open(DATASET_PATH, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([label, *features])


def count_samples():
    if not os.path.exists(DATASET_PATH):
        return Counter()

    with open(DATASET_PATH, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return Counter(row["label"] for row in reader)


def main():
    ensure_dataset_file()

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    mp_hands, mp_draw, hand_connections = get_mediapipe_hands_modules()

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    active_label_index = 0
    active_label = GESTURE_LABELS[active_label_index]
    samples = count_samples()

    print("Dataset collection started.")
    print("Controls:")
    print("  n -> next gesture")
    print("  p -> previous gesture")
    print("  s -> save current hand sample")
    print("  q -> quit")

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        landmarks_found = None
        if results.multi_hand_landmarks:
            landmarks_found = results.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, landmarks_found, hand_connections)

        cv2.putText(
            frame,
            f"Gesture: {active_label}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
        )
        cv2.putText(
            frame,
            f"Saved: {samples[active_label]}",
            (10, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        cv2.putText(
            frame,
            "n/p: change gesture | s: save sample | q: quit",
            (10, 440),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2,
        )

        cv2.imshow("Gesture Data Collector", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break
        if key == ord("n"):
            active_label_index = (active_label_index + 1) % len(GESTURE_LABELS)
            active_label = GESTURE_LABELS[active_label_index]
        if key == ord("p"):
            active_label_index = (active_label_index - 1) % len(GESTURE_LABELS)
            active_label = GESTURE_LABELS[active_label_index]
        if key == ord("s"):
            if landmarks_found is None:
                print("No hand detected. Sample not saved.")
            else:
                features = normalize_landmarks(landmarks_found)
                append_sample(active_label, features)
                samples[active_label] += 1
                print(f"Saved sample for {active_label}. Total: {samples[active_label]}")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
