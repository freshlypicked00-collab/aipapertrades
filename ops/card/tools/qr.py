"""QR code for the card: encode with OpenCV, return the module matrix, write an SVG path, and decode it back."""
import cv2, numpy as np, sys

def matrix(text, level='M'):
    p = cv2.QRCodeEncoder_Params()
    p.correction_level = {'L': cv2.QRCODE_ENCODER_CORRECT_LEVEL_L, 'M': cv2.QRCODE_ENCODER_CORRECT_LEVEL_M,
                          'Q': cv2.QRCODE_ENCODER_CORRECT_LEVEL_Q, 'H': cv2.QRCODE_ENCODER_CORRECT_LEVEL_H}[level]
    enc = cv2.QRCodeEncoder_create(p)
    img = enc.encode(text)               # 1 px per module, with a quiet zone
    dark = (img < 128)
    ys, xs = np.where(dark)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    m = dark[y0:y1 + 1, x0:x1 + 1]
    assert m.shape[0] == m.shape[1] and (m.shape[0] - 17) % 4 == 0, m.shape
    return m

def svg_path(m, x=0.0, y=0.0, mod=1.0):
    # one path, merged runs per row, so the printer gets clean vector squares
    d = []
    for r in range(m.shape[0]):
        c = 0
        while c < m.shape[1]:
            if m[r, c]:
                s = c
                while c < m.shape[1] and m[r, c]:
                    c += 1
                d.append(f'M{x + s * mod:.4f} {y + r * mod:.4f}h{(c - s) * mod:.4f}v{mod:.4f}h{-(c - s) * mod:.4f}z')
            else:
                c += 1
    return ''.join(d)

def decode_png(path):
    img = cv2.imread(path)
    out = []
    det = cv2.QRCodeDetector()
    t, pts, _ = det.detectAndDecode(img)
    out.append(('QRCodeDetector', t))
    try:
        ar = cv2.QRCodeDetectorAruco()
        t2, pts2, _ = ar.detectAndDecode(img)
        out.append(('QRCodeDetectorAruco', t2))
    except Exception as e:
        out.append(('QRCodeDetectorAruco', 'n/a ' + str(e)[:60]))
    return out

if __name__ == '__main__':
    t = sys.argv[1] if len(sys.argv) > 1 else 'https://papertrades.ai/?utm_source=card'
    for lv in 'LMQH':
        m = matrix(t, lv)
        print(lv, 'modules', m.shape[0], 'version', (m.shape[0] - 17) // 4)
