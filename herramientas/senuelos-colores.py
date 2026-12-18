# Variantes de color de los señuelos 3D (Pique), basadas en las familias de color de la caja de Nicolás:
# sardina (natural con pintas), lomo negro y plata, rosado holográfico, colorido (rosado con manchas), y rojo y blanco (vinilo).
# Conserva el detalle de la textura (escamas, lámina) y cambia el color base.
import numpy as np, cv2, os
D = 'img/3d/v2/'
REAL = set()  # todos con colores generados
IDS = ['minnow', 'jerk', 'crank', 'vib', 'paseante', 'popper', 'jig', 'slow', 'vinilo']
SUPERFICIE = {'popper', 'paseante'}
METAL = {'vinilo': .79}  # cabeza de plomo: no se pinta
OJO_X = {'minnow': .86, 'jerk': .87, 'crank': .78, 'vib': .80, 'paseante': .86, 'popper': .82, 'jig': .88, 'slow': .86, 'vinilo': .79}
def mascara(img):
    m = (cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 2] > 70).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
def mezcla(c1, c2, k): return c1[None, None] * (1 - k[..., None]) + c2[None, None] * k[..., None]
def suave(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
for i in IDS:
    f = D + f'{i}-cuerpo.webp'
    if not os.path.exists(f): continue
    img = cv2.imread(f); h, w = img.shape[:2]; m = mascara(img)
    orig = img[:, :, ::-1].astype(np.float32)
    L = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    t = np.zeros((h, w), np.float32)
    top = np.zeros(w); bot = np.zeros(w)
    for x in range(w):
        ys = np.where(m[:, x])[0]
        if len(ys) < 3: continue
        a, b = ys[0], ys[-1]; top[x], bot[x] = a, b; t[:, x] = np.clip((np.arange(h) - a) / max(1, b - a), 0, 1)
    t = cv2.GaussianBlur(t, (0, 0), 6)
    xs = np.repeat((np.arange(w)[None, :] / w), h, 0)
    med = max(.05, float(L[m > 0].mean()))
    det = np.clip(.62 + .55 * (L - med) / med, .35, 1.45)
    prot = cv2.GaussianBlur(((L < .12) | (L > .93)).astype(np.float32), (0, 0), 1.5)[..., None]
    def pintas(base, n=7, x0=.14, x1=.74, ty=.42, r=.045, col=(18, 18, 22)):
        out = base.copy()
        for k in range(n):
            x = int((x0 + (x1 - x0) * k / (n - 1)) * w)
            if not bot[x]: continue
            y = int(top[x] + ty * (bot[x] - top[x])); rr = max(3, int(r * (bot[x] - top[x])))
            mk = np.zeros((h, w), np.float32); cv2.circle(mk, (x, y), rr, 1, -1, cv2.LINE_AA); mk = cv2.GaussianBlur(mk, (0, 0), 1)[..., None]
            out = out * (1 - mk) + np.array(col, np.float32) * mk
        return out
    def manchas(base):
        out = base.copy()
        cols = [(250, 214, 40), (70, 175, 245), (240, 90, 200), (250, 214, 40), (70, 175, 245)]
        for k, c in enumerate(cols):
            x = int((.16 + .14 * k) * w)
            if not bot[x]: continue
            y = int(top[x] + .45 * (bot[x] - top[x])); rr = max(6, int(.22 * (bot[x] - top[x])))
            mk = np.zeros((h, w), np.float32); cv2.circle(mk, (x, y), rr, 1, -1, cv2.LINE_AA); mk = cv2.GaussianBlur(mk, (0, 0), rr * .18)[..., None] * .9
            out = out * (1 - mk) + np.array(c, np.float32) * det[..., None] * mk
        return out
    plata = np.array((222, 226, 232), np.float32)
    var = {}
    # sardina: la textura original con pintas negras en el flanco
    var['natural'] = orig.copy() if i in REAL else pintas(orig)
    # lomo negro y plata
    var['negro'] = mezcla(np.array((22, 22, 28), np.float32), plata, suave((t - .30) / .28)) * det[..., None]
    if i == 'vinilo':
        var['rojo'] = mezcla(np.array((214, 30, 44), np.float32), np.array((236, 238, 242), np.float32), suave((t - .45) / .3)) * det[..., None]
    else:
        # rosado holográfico: bordes rosados, flanco plata
        borde = np.maximum(suave((.34 - t) / .2), suave((t - .72) / .16))
        ros = mezcla(plata, np.array((238, 66, 150), np.float32), borde) * det[..., None]
        if i not in REAL: var['rosado'] = ros
        var['colorido'] = manchas(ros)
    if i in SUPERFICIE:
        # superficie: natural, hueso y colores vivos (rosado y colorido), como los poppers que se usan en la costa
        var['hueso'] = mezcla(np.array((236, 228, 206), np.float32), np.array((244, 240, 228), np.float32), suave((t - .3) / .4)) * det[..., None]
        var.pop('negro')
    if i in SUPERFICIE:
        d = OJO_X[i] - .82  # la cabeza del paseante está un poco más adelante
        # superficie: colores vivos de los poppers de mar (rayas y puntos, no manchas)
        var.pop('rosado'); var.pop('colorido')
        ros = pintas(mezcla(np.array((240, 70, 150), np.float32), np.array((238, 236, 240), np.float32), suave((t - .22) / .36)) * det[..., None], ty=.5)
        gar = (np.exp(-((xs - .73 - d) / .07) ** 2 - ((t - .74) / .2) ** 2))[..., None]
        var['rosapuntos'] = ros * (1 - gar) + np.array((250, 214, 40), np.float32) * det[..., None] * gar
        cuerpo = mezcla(np.array((196, 228, 36), np.float32), np.array((246, 246, 204), np.float32), suave((t - .35) / .4))
        var['rojolimon'] = (cuerpo * (1 - suave((xs - .68 - d) / .1)[..., None]) + np.array((214, 28, 40), np.float32) * suave((xs - .68 - d) / .1)[..., None]) * det[..., None]
    # lámina holográfica del original: el brillo arcoíris se mantiene en todos los colores, como en los señuelos reales
    hsvo = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    zona = np.clip((hsvo[:, :, 2] - 120) / 90, 0, 1) * np.clip((125 - hsvo[:, :, 1]) / 60, 0, 1) * (m > 0)
    zona = cv2.GaussianBlur(zona, (0, 0), 2)[..., None]
    base_o = cv2.GaussianBlur(orig, (0, 0), 10)
    detalle = orig - base_o                                   # reflejos y escamas
    gris_o = orig.mean(2, keepdims=True)
    tono = (orig - gris_o) * 1.6                              # colores del arcoíris
    for c, out in var.items():
        if c != 'natural':
            out = out + (detalle * 0.9 + tono * 0.85) * zona
        out = np.clip(out, 0, 255)
        if c != 'natural': out = out * (1 - prot * .7) + orig * prot * .7
        if i == 'popper':  # boca roja traslúcida, como en casi todos los poppers de mar
            kb = (suave((xs - .925) / .03) * suave((t - .22) / .1) * suave((.94 - t) / .08) * (m > 0))[..., None]
            Lb = out.mean(2, keepdims=True) / 255
            roja = np.array((200, 22, 34), np.float32) * (.45 + .9 * Lb)
            out = np.clip(out * (1 - kb * .85) + roja * kb * .85, 0, 255)
        if i == 'popper':  # boca más definida: más nitidez y contraste en la cabeza
            bl = cv2.GaussianBlur(out, (0, 0), 2.2); sharp = np.clip(out + 1.1 * (out - bl), 0, 255)
            kb = np.clip((xs - .74) / .06, 0, 1)[..., None]; out = out * (1 - kb) + sharp * kb
        if i in METAL: km = np.clip((xs - METAL[i]) / .03, 0, 1)[..., None]; out = out * (1 - km) + orig * km
        mm = m[..., None].astype(np.float32); out = out * mm + orig * (1 - mm)
        cv2.imwrite(D + f'{i}-cuerpo-{c}.webp', cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 90])
    print(i, list(var))
