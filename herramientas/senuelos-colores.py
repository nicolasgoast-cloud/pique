# Variantes de color por condición para los señuelos 3D (Pique).
# Toma la textura del cuerpo (img/3d/v2/{id}-cuerpo.webp), conserva el detalle (escamas, brillo)
# y cambia el color base: lomo arriba, panza abajo, como se pintan los señuelos reales.
import numpy as np, cv2, sys, os
D = 'img/3d/v2/'
PAL = {  # (lomo, panza) en RGB
    'nublado': ((28, 28, 34), (226, 182, 74)),     # negro y dorado
    'turbia':  ((176, 222, 36), (246, 248, 214)),  # chartreuse
    'noche':   ((16, 20, 46), (40, 44, 86)),       # negro azulado: silueta
    'payaso':  None,                               # cuerpo blanco, cabeza roja
}
IDS = ['minnow', 'jerk', 'crank', 'vib', 'paseante', 'popper', 'jig', 'slow', 'vinilo', 'potera', 'cuchara']
CABEZA = {'minnow': .80, 'jerk': .82, 'crank': .70, 'vib': .72, 'paseante': .80, 'popper': .76}
METAL = {'vinilo': .79}
def mascara(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = (hsv[:, :, 2] > 70).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return m
for i in IDS:
    f = D + f'{i}-cuerpo.webp'
    if not os.path.exists(f): continue
    img = cv2.imread(f); h, w = img.shape[:2]; m = mascara(img)
    L = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    # posición vertical dentro del cuerpo, columna por columna
    t = np.zeros((h, w), np.float32)
    for x in range(w):
        ys = np.where(m[:, x])[0]
        if len(ys) < 3: continue
        a, b = ys[0], ys[-1]; t[:, x] = np.clip((np.arange(h) - a) / max(1, b - a), 0, 1)
    t = cv2.GaussianBlur(t, (0, 0), 6)
    k = np.clip((t - .38) / .3, 0, 1); k = k * k * (3 - 2 * k)  # transición lomo-panza
    med = max(.05, float(L[m > 0].mean()))
    det = np.clip(.62 + .55 * (L - med) / med, .35, 1.45)  # detalle relativo
    for c, pal in PAL.items():
        if pal is None:
            if i not in CABEZA: continue
            xs = np.arange(w)[None, :] / w; kh = np.clip((xs - CABEZA[i]) / .05, 0, 1); kh = np.repeat(kh, h, 0)
            lomo = np.array((242, 242, 240), np.float32); roja = np.array((206, 28, 32), np.float32)
            base = lomo[None, None] * (1 - kh[..., None]) + roja[None, None] * kh[..., None]
        else:
            lo, pa = np.array(pal[0], np.float32), np.array(pal[1], np.float32)
            base = lo[None, None] * (1 - k[..., None]) + pa[None, None] * k[..., None]
        out = np.clip(base * det[..., None], 0, 255)
        # los ojos y las partes muy oscuras o muy claras conservan su tono original
        prot = ((L < .12) | (L > .93)).astype(np.float32); prot = cv2.GaussianBlur(prot, (0, 0), 1.5)[..., None]
        orig = img[:, :, ::-1].astype(np.float32)
        out = out * (1 - prot * .7) + orig * prot * .7
        if i in METAL:  # la cabeza de plomo queda de metal
            xs = np.arange(w)[None, :] / w; km = np.repeat(np.clip((xs - METAL[i]) / .03, 0, 1), h, 0)[..., None]
            out = out * (1 - km) + orig * km
        mm = m[..., None].astype(np.float32)
        out = out * mm + orig * (1 - mm)
        cv2.imwrite(D + f'{i}-cuerpo-{c}.webp', cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 90])
    print(i)
