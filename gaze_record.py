# import cv2
# import os
# import csv
# import time
# from gaze_tracking import GazeTracking
# from http.server import BaseHTTPRequestHandler, HTTPServer
# import threading
# from datetime import datetime
# from screeninfo import get_monitors
# import json

# word_boxes = {}
# print("CSV will be saved at:", os.path.abspath("gaze_log.csv"))
# # -----------------------------
# # Global variable for page ID
# # -----------------------------
# current_page_id = "page1"

# # -----------------------------
# # Simple HTTP server to receive page ID
# # -----------------------------
# # class PageIDHandler(BaseHTTPRequestHandler):
# #     def do_GET(self):
# #         global current_page_id
# #         if self.path.startswith("/page="):
# #             current_page_id = self.path.split("=")[1]
# #         self.send_response(200)
# #         self.end_headers()
# class PageIDHandler(BaseHTTPRequestHandler):
#     def do_POST(self):
#         global word_boxes
#         if self.path == "/words":
#             content_length = int(self.headers['Content-Length'])
#             body = self.rfile.read(content_length)
#             data = json.loads(body.decode("utf-8"))
#             word_boxes[data["page"]] = data["words"]
#             self.send_response(200)
#             self.end_headers()

#     def do_GET(self):
#         global current_page_id
#         if self.path.startswith("/page="):
#             current_page_id = self.path.split("=")[1]
#         self.send_response(200)
#         self.end_headers()

# def start_server():
#     server = HTTPServer(("localhost", 8000), PageIDHandler)
#     server.serve_forever()

# # Start server in background thread
# threading.Thread(target=start_server, daemon=True).start()

# # -----------------------------
# # Gaze Tracking Setup
# # -----------------------------
# gaze = GazeTracking()
# webcam = cv2.VideoCapture(0)

# # Video writer
# fourcc = cv2.VideoWriter_fourcc(*"XVID")
# # out = cv2.VideoWriter(
# #     "webcam_recording.avi",
# #     fourcc,
# #     20.0,
# #     (int(webcam.get(3)), int(webcam.get(4)))
# # )



# fps = webcam.get(cv2.CAP_PROP_FPS)
# print("Webcam FPS reported by OpenCV:", fps)

# # Fallback if webcam doesn't report FPS
# if fps == 0 or fps is None:
#     fps = 30.0

# out = cv2.VideoWriter(
#     "webcam_recording.avi",
#     fourcc,
#     fps,
#     (int(webcam.get(3)), int(webcam.get(4)))
# )


# # CSV logging
# csv_file = open("gaze_log.csv", "w", newline="")
# csv_writer = csv.writer(csv_file)
# csv_writer.writerow([
#     "unix_timestamp",
#     "readable_timestamp",
#     "page_id",
#     "gaze_state",
#     "left_pupil_x",
#     "left_pupil_y",
#     "right_pupil_x",
#     "right_pupil_y"
# ])


# # -----------------------------
# # Main loop
# # -----------------------------
# while True:
#     ret, frame = webcam.read()
#     if not ret:
#         break

#     gaze.refresh(frame)
#     annotated = gaze.annotated_frame()

#     # Gaze state
#     if gaze.is_blinking():
#         gaze_state = "blinking"
#     elif gaze.is_right():
#         gaze_state = "right"
#     elif gaze.is_left():
#         gaze_state = "left"
#     elif gaze.is_center():
#         gaze_state = "center"
#     else:
#         gaze_state = "unknown"

#     left = gaze.pupil_left_coords()
#     right = gaze.pupil_right_coords()

#     # timestamp = time.time()
#     unix_ts = time.time()
#     readable_ts = datetime.fromtimestamp(unix_ts).strftime("%Y-%m-%d %H:%M:%S.%f")


#     # csv_writer.writerow([
#     #     timestamp,
#     #     current_page_id,
#     #     gaze_state,
#     #     left[0] if left else None,
#     #     left[1] if left else None,
#     #     right[0] if right else None,
#     #     right[1] if right else None
#     # ])
#     csv_writer.writerow([
#     unix_ts,
#     readable_ts,
#     current_page_id,
#     gaze_state,
#     left[0] if left else None,
#     left[1] if left else None,
#     right[0] if right else None,
#     right[1] if right else None
# ])



#     out.write(annotated)
#     cv2.imshow("Gaze Recording", annotated)

#     if cv2.waitKey(1) == 27:
#         break

# # Cleanup
# csv_file.close()
# webcam.release()
# out.release()
# cv2.destroyAllWindows()
import cv2
import csv
import time
import json
import threading
import numpy as np
from http.server import BaseHTTPRequestHandler, HTTPServer
from gaze_tracking import GazeTracking
from screeninfo import get_monitors

# =========================
# GLOBAL STATE
# =========================
latest_gaze = {"x": None, "y": None}
current_page = "page1"
current_word = None

calib_screen = []
calib_pupil = []

A_x = None
A_y = None

# =========================
# HTTP SERVER
# =========================
class Server(BaseHTTPRequestHandler):

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_GET(self):
        global latest_gaze, current_page, current_word

        if self.path == "/gaze":
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(latest_gaze).encode())
            return

        if self.path.startswith("/page="):
            current_page = self.path.split("=")[1]

        if self.path.startswith("/word="):
            current_word = self.path.split("=")[1]

        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_POST(self):
        global calib_screen, calib_pupil

        if self.path == "/calib_point":
            length = int(self.headers["Content-Length"])
            data = json.loads(self.rfile.read(length).decode())

            # pupil captured from latest frame
            if last_pupil is not None:
                calib_screen.append([data["sx"], data["sy"]])
                calib_pupil.append([last_pupil[0], last_pupil[1]])

            self.send_response(200)
            self._cors()
            self.end_headers()

def start_server():
    HTTPServer(("localhost", 8000), Server).serve_forever()

threading.Thread(target=start_server, daemon=True).start()

# =========================
# SCREEN (LOGICAL)
# =========================
monitor = get_monitors()[0]
LOGICAL_W = monitor.width // 2
LOGICAL_H = monitor.height // 2

# =========================
# CAMERA + GAZE
# =========================
gaze = GazeTracking()
cam = cv2.VideoCapture(0)

CAM_W = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
CAM_H = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

last_pupil = None

# =========================
# CSV
# =========================
csv_file = open("gaze_log.csv", "w", newline="")
writer = csv.writer(csv_file)
writer.writerow(["time", "page", "gaze_x", "gaze_y", "word"])

# =========================
# MAIN LOOP
# =========================
while True:
    ret, frame = cam.read()
    if not ret:
        break

    gaze.refresh(frame)
    left = gaze.pupil_left_coords()
    last_pupil = left

    if left is not None:
        px, py = left

        if A_x is not None:
            gx = A_x[0]*px + A_x[1]*py + A_x[2]
            gy = A_y[0]*px + A_y[1]*py + A_y[2]
        else:
            gx = px * LOGICAL_W / CAM_W
            gy = py * LOGICAL_H / CAM_H

        latest_gaze["x"] = int(gx)
        latest_gaze["y"] = int(gy)
    else:
        latest_gaze["x"] = None
        latest_gaze["y"] = None

    writer.writerow([
        time.time(),
        current_page,
        latest_gaze["x"],
        latest_gaze["y"],
        current_word
    ])

    cv2.imshow("Webcam", frame)

    if cv2.waitKey(1) == 27:
        break

# =========================
# FIT CALIBRATION
# =========================
if len(calib_screen) >= 4:
    P = np.hstack([np.array(calib_pupil), np.ones((len(calib_pupil),1))])
    S = np.array(calib_screen)

    A_x, _, _, _ = np.linalg.lstsq(P, S[:,0], rcond=None)
    A_y, _, _, _ = np.linalg.lstsq(P, S[:,1], rcond=None)

    print("[INFO] Calibration fitted")

csv_file.close()
cam.release()
cv2.destroyAllWindows()
