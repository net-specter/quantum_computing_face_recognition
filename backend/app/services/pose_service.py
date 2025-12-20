import mediapipe as mp

class PoseService:
    def __init__(self):
        self.pose = mp.solutions.pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def process(self, rgb_frame):
        return self.pose.process(rgb_frame)

    def extract_keypoints(self, results):
        keypoints = {}
        if results.pose_landmarks:
            for idx, lm in enumerate(results.pose_landmarks.landmark):
                keypoints[idx] = [lm.x, lm.y]
        return keypoints
