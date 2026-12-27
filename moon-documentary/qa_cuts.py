"""Her gecisin hemen oncesi ve sonrasi yan yana: python qa_cuts.py <video> <cikti.jpg>"""
import sys
import cv2
import numpy as np

cap = cv2.VideoCapture(sys.argv[1])
prev, cuts, small, i = None, [], [], 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    s = cv2.resize(f, (384, 216))
    g = cv2.GaussianBlur(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32)
    small.append(s)
    cuts.append(0 if prev is None else float(np.abs(g - prev).mean()))
    prev = g
d = np.array(cuts)
med = np.array([np.median(d[max(0, k - 8):k + 9]) for k in range(len(d))])
hits = [k for k in range(1, len(d)) if d[k] > 5 and d[k] > 2.5 * med[k] + 2]
rows = []
for k in hits:
    pair = np.hstack([small[k - 1], np.zeros((216, 8, 3), np.uint8), small[k]])
    cv2.putText(pair, f"{k / 30:.2f}s  fark {d[k]:.0f}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1, cv2.LINE_AA)
    rows.append(pair)
rows += [np.zeros_like(rows[0])] * (len(rows) % 2)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack([rows[j], np.full((216, 24, 3), 90, np.uint8), rows[j + 1]]) for j in range(0, len(rows), 2)]))
print([round(k / 30, 2) for k in hits])
