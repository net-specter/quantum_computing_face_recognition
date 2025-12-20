import mediapipe as mp

class FaceService:
    def __init__(self):
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=False,
            refine_landmarks=True,  # includes iris
            max_num_faces=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def process(self, rgb_frame):
        return self.face_mesh.process(rgb_frame)

    def extract_keypoints(self, results):
        face_points = []
        if results.multi_face_landmarks:
            for lm in results.multi_face_landmarks[0].landmark:
                face_points.append([lm.x, lm.y])
        return face_points
