import numpy as np

def compute_affine(cam_pts, screen_pts):
    A = []
    B = []

    for (x, y), (X, Y) in zip(cam_pts, screen_pts):
        A.append([x, y, 1, 0, 0, 0])
        A.append([0, 0, 0, x, y, 1])
        B.append(X)
        B.append(Y)

    A = np.array(A)
    B = np.array(B)

    params, _, _, _ = np.linalg.lstsq(A, B, rcond=None)

    H = np.array([
        [params[0], params[1], params[2]],
        [params[3], params[4], params[5]],
        [0, 0, 1]
    ])

    return H


def gaze_to_screen(x, y, H):
    vec = np.array([x, y, 1])
    out = H @ vec
    return int(out[0]), int(out[1])
