try:
    import mediapipe as mp
except ImportError:  # pragma: no cover - dependency check only
    mp = None


def get_mediapipe_hands_modules():
    if mp is None:
        raise ImportError("mediapipe is not installed")

    try:
        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils
        hand_connections = mp.solutions.hands.HAND_CONNECTIONS
        return mp_hands, mp_draw, hand_connections
    except AttributeError:
        from mediapipe.python.solutions import drawing_utils
        from mediapipe.python.solutions import hands

        return hands, drawing_utils, hands.HAND_CONNECTIONS

