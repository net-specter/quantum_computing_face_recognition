import mediapipe as mp

class HandService:
    def __init__(self):
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def process(self, rgb_frame):
        return self.hands.process(rgb_frame)

    def extract_keypoints(self, results):
        all_hands = []
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                hand_points = []
                for lm in hand_landmarks.landmark:
                    hand_points.append([lm.x, lm.y])
                all_hands.append(hand_points)
        return all_hands
