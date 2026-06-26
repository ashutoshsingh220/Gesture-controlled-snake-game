import math


def _distance(point_a, point_b):
    return math.sqrt(
        (point_a.x - point_b.x) ** 2
        + (point_a.y - point_b.y) ** 2
        + (point_a.z - point_b.z) ** 2
    )


def normalize_landmarks(hand_landmarks):
    wrist = hand_landmarks.landmark[0]
    middle_mcp = hand_landmarks.landmark[9]
    index_mcp = hand_landmarks.landmark[5]
    pinky_mcp = hand_landmarks.landmark[17]

    scale = max(
        _distance(wrist, middle_mcp),
        _distance(index_mcp, pinky_mcp),
        1e-6,
    )

    normalized = []
    for landmark in hand_landmarks.landmark:
        normalized.extend(
            [
                (landmark.x - wrist.x) / scale,
                (landmark.y - wrist.y) / scale,
                (landmark.z - wrist.z) / scale,
            ]
        )
    return normalized

