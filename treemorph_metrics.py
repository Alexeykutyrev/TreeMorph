"""TreeMorph — excerpt: trunk morphology indices from six keypoints P0-P5.

This file contains only the index formulas, Equations (7)-(11) of the article
Kutyrev et al., "Keypoint-Based Assessment of Apple Tree Trunk Morphology for Robotic Orchard Monitoring"
(Agriculture, MDPI). Keypoint detection, video processing, orchard map, RTK, MQTT, database and the user
interface of TreeMorph are not included; they are available from the corresponding author on request
(alexeykutyrev@gmail.com).

kps: array of shape (6, 2) with image coordinates (u, v) in pixels, v axis pointing down, P0 = root collar.
"""
import numpy as np

H_THRESHOLD = 50.0   # a tree is defective if H < 50 or V < 0.70
V_THRESHOLD = 0.70


def verticality(kps):
    if len(kps) < 2:
        return 0.0
    angles = [float(np.degrees(np.arctan2(abs((kps[i + 1] - kps[i])[0]), abs((kps[i + 1] - kps[i])[1]))))
              for i in range(len(kps) - 1)]
    return float(np.clip(1.0 - min(np.mean(angles) / 45.0, 1.0), 0.0, 1.0)) if angles else 0.0


def straightness(kps, dv=None):
    if len(kps) < 3:
        return 0.0
    if not dv:
        xm = np.mean(kps[:, 0])
        dv = [abs(kps[i, 0] - xm) for i in range(len(kps))]
    md = np.mean(dv)
    w = np.max(kps[:, 0]) - np.min(kps[:, 0]) if len(kps) > 0 else 1.0
    return float(np.clip(1.0 - min(md / (w * 0.5), 1.0), 0.0, 1.0)) if w > 0 else 0.0


def taper(kps):
    if len(kps) < 3:
        return 0.0
    y = kps[:, 1]
    ym, yM = np.min(y), np.max(y)
    bi = y > yM - (yM - ym) * 0.3
    ti = y < ym + (yM - ym) * 0.3
    if np.sum(bi) == 0 or np.sum(ti) == 0:
        return 0.0
    bw = np.max(kps[bi, 0]) - np.min(kps[bi, 0])
    tw = np.max(kps[ti, 0]) - np.min(kps[ti, 0])
    if bw == 0:
        return 0.0
    r = tw / bw
    if 0.3 <= r <= 0.7:
        return 1.0
    return float(np.clip(r / 0.3 if r < 0.3 else max(0, 1.0 - (r - 0.7) / 0.3), 0.0, 1.0))


def symmetry(kps):
    if len(kps) < 2:
        return 0.0
    xs = kps[:, 0]
    cx = np.mean(xs)
    L = xs[xs < cx]
    R = xs[xs > cx]
    if len(L) == 0 or len(R) == 0:
        return 0.0
    Lr = 2 * cx - L
    tt = sum(abs(l - min(R, key=lambda r: abs(r - l))) for l in Lr)
    md = np.max(xs) - np.min(xs)
    return float(np.clip(1.0 - (tt / (len(Lr) * md)), 0.0, 1.0)) if md > 0 else 0.0


def health(v, s, t, sy):
    return float(np.clip((0.35 * v + 0.30 * s + 0.20 * t + 0.15 * sy) * 100, 0.0, 100.0))


def health_band(h):
    """Colour band name for H."""
    if h is None:
        return "none"
    if h >= 80:
        return "excellent"
    if h >= 60:
        return "good"
    if h >= 50:
        return "fair"
    return "poor"
