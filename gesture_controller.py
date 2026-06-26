from collections import Counter, deque
import math

from mediapipe_compat import get_mediapipe_hands_modules, mp

try:
    import cv2
except ImportError:
    cv2 = None


class GestureController:
    def __init__(
        self,
        smoothing_window=4,
        direction_threshold=0.09,
        sector_tolerance_degrees=28,
        camera_index=0,
        frame_width=480,
        frame_height=360,
        show_window=True,
    ):
        self.smoothing_window = smoothing_window
        self.direction_threshold = direction_threshold
        self.sector_tolerance_degrees = sector_tolerance_degrees
        self.camera_index = camera_index
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.show_window = show_window

        self.cap = None
        self.hands = None
        self.mp_draw = None
        self.hand_connections = None
        self.recent_predictions = deque(maxlen=smoothing_window)
        self.status_message = "Finger control unavailable"
        self.enabled = False

        self._initialize()

    def _initialize(self):
        if cv2 is None or mp is None:
            self.status_message = "Install opencv-python and mediapipe for finger control"
            return

        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                self.status_message = "Webcam not available"
                return

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        mp_hands, self.mp_draw, self.hand_connections = get_mediapipe_hands_modules()
        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=0,
            min_detection_confidence=0.55,
            min_tracking_confidence=0.55,
        )
        self.status_message = "Finger control active"
        self.enabled = True

    def _distance(self, point_a, point_b):
        return math.sqrt(
            (point_a.x - point_b.x) ** 2
            + (point_a.y - point_b.y) ** 2
            + (point_a.z - point_b.z) ** 2
        )

    def _hand_scale(self, landmarks):
        return max(
            self._distance(landmarks[0], landmarks[9]),
            self._distance(landmarks[5], landmarks[17]),
            1e-6,
        )

    def _finger_is_visible(self, landmarks, scale):
        index_tip = landmarks[8]
        index_pip = landmarks[6]
        index_mcp = landmarks[5]
        tip_to_mcp = self._distance(index_tip, index_mcp)
        pip_to_mcp = self._distance(index_pip, index_mcp)
        return tip_to_mcp > pip_to_mcp * 0.9 and tip_to_mcp > scale * 0.35

    def _finger_vector(self, landmarks):
        index_tip = landmarks[8]
        index_pip = landmarks[6]
        index_mcp = landmarks[5]

        # Blend the full finger direction and the fingertip segment so wrist rotation matters less.
        dx = ((index_tip.x - index_mcp.x) * 0.7) + ((index_tip.x - index_pip.x) * 0.3)
        dy = ((index_tip.y - index_mcp.y) * 0.7) + ((index_tip.y - index_pip.y) * 0.3)
        return dx, dy

    def _angle_distance(self, angle_a, angle_b):
        return abs((angle_a - angle_b + 180) % 360 - 180)

    def _detect_direction(self, hand_landmarks):
        landmarks = hand_landmarks.landmark
        scale = self._hand_scale(landmarks)
        if not self._finger_is_visible(landmarks, scale):
            return None, 0.0, None

        dx, dy = self._finger_vector(landmarks)
        dx /= scale
        dy /= scale
        magnitude = math.sqrt(dx * dx + dy * dy)

        if magnitude < self.direction_threshold:
            return None, magnitude, (dx, dy)

        # Convert the finger vector to a stable angle sector:
        # right=0, up=90, left=180, down=270.
        angle = (math.degrees(math.atan2(-dy, dx)) + 360) % 360
        sectors = {
            "RIGHT": 0,
            "UP": 90,
            "LEFT": 180,
            "DOWN": 270,
        }
        direction = min(sectors, key=lambda key: self._angle_distance(angle, sectors[key]))
        angle_error = self._angle_distance(angle, sectors[direction])

        if angle_error > self.sector_tolerance_degrees:
            return None, magnitude, (dx, dy)

        confidence = max(0.0, 1.0 - (angle_error / max(self.sector_tolerance_degrees, 1e-6)))

        return direction, confidence, (dx, dy)

    def process_frame(self):
        result = {
            "available": self.enabled,
            "gesture": None,
            "confidence": 0.0,
            "message": self.status_message,
            "quit_requested": False,
            "raw_prediction": "NO_HAND",
        }

        if not self.enabled:
            return result

        success, frame = self.cap.read()
        if not success:
            result["message"] = "Failed to read webcam frame"
            return result

        frame = cv2.flip(frame, 1)
        frame.flags.writeable = False
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hand_results = self.hands.process(rgb)
        frame.flags.writeable = True

        display_label = "NO_HAND"
        confidence = 0.0

        if hand_results.multi_hand_landmarks:
            hand_landmarks = hand_results.multi_hand_landmarks[0]
            self.mp_draw.draw_landmarks(frame, hand_landmarks, self.hand_connections)

            direction, confidence, vector = self._detect_direction(hand_landmarks)
            if direction:
                self.recent_predictions.append(direction)
                display_label, support = Counter(self.recent_predictions).most_common(1)[0]
                if support >= max(2, len(self.recent_predictions) // 2 + 1):
                    result["gesture"] = display_label
                else:
                    result["gesture"] = direction
                result["raw_prediction"] = direction
            else:
                self.recent_predictions.clear()
                display_label = "POINT WITH INDEX"
                result["raw_prediction"] = "NO_DIRECTION"

            if vector is not None:
                index_mcp = hand_landmarks.landmark[5]
                index_tip = hand_landmarks.landmark[8]
                start_point = (
                    int(index_mcp.x * self.frame_width),
                    int(index_mcp.y * self.frame_height),
                )
                end_point = (
                    int(index_tip.x * self.frame_width),
                    int(index_tip.y * self.frame_height),
                )
                cv2.arrowedLine(frame, start_point, end_point, (0, 255, 255), 3, tipLength=0.2)

        if self.show_window:
            cv2.putText(
                frame,
                f"Direction: {display_label}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                frame,
                f"Confidence: {confidence:.2f}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
            )
            cv2.putText(
                frame,
                "Slightly tilt your index finger to steer. Press q to quit preview.",
                (10, self.frame_height - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 0),
                2,
            )
            cv2.imshow("Gesture Control Preview", frame)
            pressed_key = cv2.waitKey(1) & 0xFF
            if pressed_key == ord("q"):
                result["quit_requested"] = True

        result["confidence"] = confidence
        return result

    def close(self):
        if self.cap is not None:
            self.cap.release()
        if cv2 is not None and self.show_window:
            cv2.destroyAllWindows()
