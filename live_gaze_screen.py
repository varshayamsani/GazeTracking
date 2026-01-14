import cv2
import pickle
from gaze_tracking import GazeTracking
from gaze_mapping import gaze_to_screen

# -----------------------------
# Load calibration
# -----------------------------
with open("calibration.pkl", "rb") as f:
    affine = pickle.load(f)

gaze = GazeTracking()
webcam = cv2.VideoCapture(0)

# -----------------------------
# Live gaze loop
# -----------------------------
while True:
    ret, frame = webcam.read()
    if not ret:
        continue

    gaze.refresh(frame)
    frame = gaze.annotated_frame()

    left = gaze.pupil_left_coords()
    right = gaze.pupil_right_coords()

    if left and right:
        x_cam = (left[0] + right[0]) / 2
        y_cam = (left[1] + right[1]) / 2

        xs, ys = gaze_to_screen(x_cam, y_cam, affine)

        cv2.putText(
            frame,
            f"Screen gaze: ({xs}, {ys})",
            (30, 40),
            cv2.FONT_HERSHEY_DUPLEX,
            1,
            (0, 255, 0),
            2
        )

    cv2.imshow("Live Screen Gaze", frame)

    if cv2.waitKey(1) == 27:
        break

webcam.release()
cv2.destroyAllWindows()
