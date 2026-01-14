import cv2
import time
import numpy as np
import matplotlib.pyplot as plt
from gaze_tracking import GazeTracking

# -------------------------------
# Configuration
# -------------------------------
SCREEN_W = 1280
SCREEN_H = 720
SAMPLES_PER_POINT_TIME = 3  # seconds

# 4 fixed calibration points (screen coordinates)
calibration_points = [
    (SCREEN_W // 4, SCREEN_H // 4),         # top-left
    (3 * SCREEN_W // 4, SCREEN_H // 4),     # top-right
    (SCREEN_W // 4, 3 * SCREEN_H // 4),     # bottom-left
    (3 * SCREEN_W // 4, 3 * SCREEN_H // 4)  # bottom-right
]

# -------------------------------
# Initialize gaze tracking
# -------------------------------
gaze = GazeTracking()
webcam = cv2.VideoCapture(0)

all_gaze_data = []  # list of dicts

# -------------------------------
# Calibration loop
# -------------------------------
for idx, (tx, ty) in enumerate(calibration_points):

    print(f"[INFO] Look at point {idx + 1}")
    time.sleep(1)

    start_time = time.time()
    gaze_points = []

    while time.time() - start_time < SAMPLES_PER_POINT_TIME:
        ret, frame = webcam.read()
        if not ret:
            continue

        gaze.refresh(frame)
        frame = gaze.annotated_frame()

        # Draw target point
        cv2.circle(frame, (tx, ty), 12, (0, 0, 255), -1)
        cv2.putText(
            frame,
            f"Look at the RED point ({idx + 1}/4)",
            (30, 40),
            cv2.FONT_HERSHEY_DUPLEX,
            1,
            (255, 255, 255),
            2
        )

        # Get pupil coordinates
        left = gaze.pupil_left_coords()
        right = gaze.pupil_right_coords()

        if left and right:
            avg_x = (left[0] + right[0]) / 2
            avg_y = (left[1] + right[1]) / 2
            gaze_points.append((avg_x, avg_y))

        cv2.imshow("Calibration", frame)

        if cv2.waitKey(1) == 27:
            break

    all_gaze_data.append({
        "target": (tx, ty),
        "gaze": gaze_points
    })

# -------------------------------
# Cleanup
# -------------------------------
webcam.release()
cv2.destroyAllWindows()

# -------------------------------
# Plot results
# -------------------------------
plt.figure(figsize=(10, 6))
plt.xlim(0, SCREEN_W)
plt.ylim(SCREEN_H, 0)
plt.title("Gaze Estimates vs Actual Targets")

for data in all_gaze_data:
    tx, ty = data["target"]
    gaze_pts = np.array(data["gaze"])

    # Actual point (STAR)
    plt.scatter(tx, ty, marker="*", s=300)

    # Estimated gaze points (DOTS)
    if len(gaze_pts) > 0:
        plt.scatter(gaze_pts[:, 0], gaze_pts[:, 1], alpha=0.5)

plt.xlabel("Screen X")
plt.ylabel("Screen Y")
plt.grid(True)
plt.show()
