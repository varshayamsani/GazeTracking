import cv2
import time
import numpy as np
import pickle
from gaze_tracking import GazeTracking
from gaze_mapping import compute_affine

# -----------------------------
# Screen configuration
# -----------------------------
SCREEN_W = 2560
SCREEN_H = 1600
CAPTURE_TIME = 3  # seconds per point

calibration_points = [
    (SCREEN_W // 4, SCREEN_H // 4),
    (3 * SCREEN_W // 4, SCREEN_H // 4),
    (SCREEN_W // 4, 3 * SCREEN_H // 4),
    (3 * SCREEN_W // 4, 3 * SCREEN_H // 4),
]

# -----------------------------
# Init
# -----------------------------
gaze = GazeTracking()
webcam = cv2.VideoCapture(0)

cam_points = []
screen_points = []

# -----------------------------
# Calibration loop
# -----------------------------
for idx, (sx, sy) in enumerate(calibration_points):
    print(f"[INFO] Look at point {idx + 1}")
    time.sleep(1)

    start = time.time()
    gaze_samples = []

    while time.time() - start < CAPTURE_TIME:
        ret, frame = webcam.read()
        if not ret:
            continue

        gaze.refresh(frame)
        frame = gaze.annotated_frame()

        cv2.circle(frame, (sx, sy), 12, (0, 0, 255), -1)
        cv2.putText(
            frame,
            f"Look at the RED point ({idx+1}/4)",
            (30, 40),
            cv2.FONT_HERSHEY_DUPLEX,
            1,
            (255, 255, 255),
            2
        )

        left = gaze.pupil_left_coords()
        right = gaze.pupil_right_coords()

        if left and right:
            x = (left[0] + right[0]) / 2
            y = (left[1] + right[1]) / 2
            gaze_samples.append((x, y))

        cv2.imshow("Calibration", frame)
        if cv2.waitKey(1) == 27:
            break

    if len(gaze_samples) > 0:
        cam_points.append(np.mean(gaze_samples, axis=0))
        screen_points.append((sx, sy))

# -----------------------------
# Compute affine mapping
# -----------------------------
cam_points = np.array(cam_points)
screen_points = np.array(screen_points)

affine = compute_affine(cam_points, screen_points)

# Save calibration
with open("calibration.pkl", "wb") as f:
    pickle.dump(affine, f)

print("[INFO] Calibration saved")

webcam.release()
cv2.destroyAllWindows()
