"""Pronalazi gde je lice u kadru, da bi se vertikalni (9:16) isečak centrirao na osobu."""
from .util import info, resolve


def focus_x(src, a=0.0, b=None, uzoraka=8):
    try:
        import cv2
        cv2.CascadeClassifier
    except (ImportError, AttributeError):
        return 0.5
    src = resolve(src)
    dur = info(src)["trajanje"]
    b = b or dur
    cap = cv2.VideoCapture(str(src))
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    xs = []
    for i in range(uzoraka):
        t = a + (b - a) * (i + 0.5) / uzoraka
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        h, w = fr.shape[:2]
        k = 480 / max(w, h)
        small = cv2.resize(fr, (int(w * k), int(h * k)))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        faces = casc.detectMultiScale(gray, 1.1, 5, minSize=(24, 24))
        if len(faces):
            x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
            xs.append((x + fw / 2) / small.shape[1])
    cap.release()
    if not xs:
        return 0.5
    xs.sort()
    # središte lica (0..1 po širini kadra); render centrira isečak na tu tačku
    return float(xs[len(xs) // 2])
