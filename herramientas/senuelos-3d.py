# Genera los activos 3D de cada señuelo a partir de su imagen (fondo azul oscuro, cabeza a la derecha).
# Cuerpo: se infla con su textura. Resto (potas, argollas, pelo, plumas, línea): lámina plana recortada.
import cv2, numpy as np, json, base64, sys, os
OUT = '/home/claude/pique-repo/img/3d/'
CFG = {
  'minnow':   dict(amarre=[1205, 362], colgar=True, k=35, grosor=.62),
  'jerk':     dict(amarre=[1205, 346], colgar=True, k=31, grosor=.6),
  'crank':    dict(amarre=[1062, 372], colgar=True, k=41, grosor=.78),
  'vib':      dict(amarre=[874, 196], colgar=True, k=35, grosor=.5),
  'paseante': dict(colgar=True, k=35, grosor=.68),
  'popper':   dict(amarre=[1100, 362], colgar=True, k=35, grosor=.72),
  'slow':     dict(amarre=[1150, 372], colgar=True, cabeza_cuelga=True, k=35, grosor=.42),
  'jig':      dict(colgar=True, cabeza_cuelga=True, k=41, grosor=.5, xmin=.27, xmax=.965, sin_rojo=True),
  'cuchara':  dict(colgar=True, k=35, grosor=.2),
  'vinilo':   dict(amarre=[1140, 312], k=27, grosor=.7),
  'potera':   dict(k=31, grosor=.62),
  'bucktail': dict(amarre=[1055, 308], k=31, grosor=.9, xmin=.68),
  'mosca':    dict(k=21, grosor=.9, xmin=.76),
  'pluma':    dict(k=41, grosor=.9, xmin=.66),
  'sabiki':   dict(k=0),
}
def procesar(nombre, cfg, vis=False):
    im = cv2.imread(f'src/{nombre}.jpg'); H, W = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    borde = np.concatenate([lab[:, :W // 30], lab[:, -W // 30:]], 1).mean(1)
    dL = lab[:, :, 0] - borde[:, None, 0]; dC = np.linalg.norm(lab[:, :, 1:] - borde[:, None, 1:], axis=2)
    duro = ((dL > 10) | (dC > 12)).astype(np.uint8) * 255
    duro = cv2.morphologyEx(duro, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(duro)
    grande = st[1:, 4].max()
    util = np.zeros_like(duro)
    for i in range(1, n):
        if st[i, 4] > max(25, grande * 0.0015): util[lbl == i] = 255
    util = cv2.dilate(util, np.ones((5, 5), np.uint8))
    suave = np.clip(np.maximum(dL - 6, dC - 8) / 14, 0, 1) * (util > 0)
    fx, fy, fw, fh = cv2.boundingRect((suave > .3).astype(np.uint8))
    cuerpo = np.zeros((H, W), np.uint8)
    if cfg['k']:
        lleno = duro.copy(); mm = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(lleno, mm, (0, 0), 255); lleno = duro | cv2.bitwise_not(lleno)
        if cfg.get('sin_rojo'):  # amarras de hilo rojo pegadas al cuerpo
            hsv_ = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); rojo = (((hsv_[:, :, 0] < 12) | (hsv_[:, :, 0] > 165)) & (hsv_[:, :, 1] > 90) & (hsv_[:, :, 2] > 50)).astype(np.uint8)
            nr, lr, sr, _ = cv2.connectedComponentsWithStats(cv2.dilate(rojo, np.ones((5, 5), np.uint8)))
            rojo = np.isin(lr, [j for j in range(1, nr) if sr[j, 4] > 4000]).astype(np.uint8)
            lleno = lleno & ~(cv2.dilate(rojo, np.ones((9, 9), np.uint8)) * 255)
        c = cv2.morphologyEx(lleno, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (cfg['k'], cfg['k'])))
        if 'xmin' in cfg: c[:, :int(fx + fw * cfg['xmin'])] = 0
        if 'xmax' in cfg: c[:, int(fx + fw * cfg['xmax']):] = 0
        n, lbl, st, _ = cv2.connectedComponentsWithStats(c)
        if n > 1: cuerpo = ((lbl == 1 + np.argmax(st[1:, 4])) * 255).astype(np.uint8)
        cuerpo = cv2.morphologyEx(cuerpo, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    # lámina: todo lo que no es cuerpo
    sin_cuerpo = cv2.dilate(cuerpo, np.ones((3, 3), np.uint8)) == 0
    a_lam = (suave * sin_cuerpo * 255).astype(np.uint8)
    px = 1 / fw; cx, cy = fx + fw / 2, fy + fh / 2
    geo = dict(px=float(px), cx=float(cx), cy=float(cy), piezas=[])
    M = 4
    # potas que cuelgan: cada pieza suelta se exporta aparte, con su punto de giro (lo más cerca del cuerpo)
    if cfg.get('colgar') and cuerpo.max():
        n, lbl, st, _ = cv2.connectedComponentsWithStats(cv2.dilate((a_lam > 60).astype(np.uint8), np.ones((3, 3), np.uint8)))
        dist_c = cv2.distanceTransform((cuerpo == 0).astype(np.uint8), cv2.DIST_L2, 5)
        for i in range(1, n):
            if st[i, 4] < 400: continue
            comp = lbl == i
            x, y, w2, h2 = st[i, 0], st[i, 1], st[i, 2], st[i, 3]
            if w2 * h2 < 2500: continue
            ys_, xs_ = np.where(comp); k_ = np.argmin(dist_c[ys_, xs_])
            if dist_c[ys_[k_], xs_[k_]] > 25: continue  # suelta, no tocada al cuerpo
            bx, _, bw, _ = cv2.boundingRect(cuerpo)
            if not cfg.get('cabeza_cuelga') and xs_[k_] > bx + bw * 0.86: continue  # paleta y amarre: fijos
            piv = [int(xs_[k_]), int(ys_[k_])]
            x0p, y0p, x1p, y1p = max(0, x - M), max(0, y - M), min(W, x + w2 + M), min(H, y + h2 + M)
            am = (a_lam * cv2.dilate(comp.astype(np.uint8), np.ones((5, 5), np.uint8)))[y0p:y1p, x0p:x1p]
            nom = f'{nombre}-p{len(geo["piezas"])}'
            cv2.imwrite(f'/tmp/{nom}.png', np.dstack([im[y0p:y1p, x0p:x1p], am]))
            geo['piezas'].append(dict(f=nom, x0=int(x0p), y0=int(y0p), w=int(x1p - x0p), h=int(y1p - y0p), piv=piv))
            a_lam[cv2.dilate(comp.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
    lx0, ly0 = max(0, fx - M), max(0, fy - M); lx1, ly1 = min(W, fx + fw + M), min(H, fy + fh + M)
    lam = np.dstack([im, a_lam])[ly0:ly1, lx0:lx1]
    if a_lam.max() > 0:
        cv2.imwrite(f'/tmp/{nombre}-lam.png', lam)
        geo['lam'] = dict(x0=int(lx0), y0=int(ly0), w=int(lx1 - lx0), h=int(ly1 - ly0))
    if cuerpo.max():
        x0, y0, w, h = cv2.boundingRect(cuerpo); x0 -= M; y0 -= M; w += 2 * M; h += 2 * M
        cv2.imwrite(f'/tmp/{nombre}-cuerpo.png', im[y0:y0 + h, x0:x0 + w])
        dt = cv2.distanceTransform((cuerpo > 127).astype(np.uint8), cv2.DIST_L2, 5); dmax = dt.max()
        prof = np.sqrt(np.clip(1 - (1 - dt / dmax) ** 2, 0, 1))
        fuera = (cuerpo <= 127).astype(np.uint8)
        _, lab_ = cv2.distanceTransformWithLabels(fuera, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        dentro_xy = np.argwhere(fuera == 0)
        paso = max(2, round(w / 240))
        gx = np.arange(x0, x0 + w + 1, paso); gy = np.arange(y0, y0 + h + 1, paso)
        nx, ny = len(gx), len(gy)
        V = np.zeros((ny, nx, 3), np.float32); dentro = np.zeros((ny, nx), bool)
        for j, yy in enumerate(gy):
            for i, xx in enumerate(gx):
                yy2, xx2 = min(max(yy, 0), H - 1), min(max(xx, 0), W - 1)
                if fuera[yy2, xx2] == 0:
                    V[j, i] = (xx2, yy2, prof[yy2, xx2]); dentro[j, i] = True
                else:
                    ry, rx = dentro_xy[lab_[yy2, xx2] - 1]
                    V[j, i] = (rx, ry, 0.0)
        tri = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                if not (dentro[j, i] or dentro[j, i + 1] or dentro[j + 1, i] or dentro[j + 1, i + 1]): continue
                a_, b_, c_, d_ = j * nx + i, j * nx + i + 1, (j + 1) * nx + i, (j + 1) * nx + i + 1
                tri += [a_, c_, b_, b_, c_, d_]
        usados = sorted(set(tri)); remap = {v: k for k, v in enumerate(usados)}
        Vu = V.reshape(-1, 3)[usados]; T = np.array([remap[t] for t in tri], np.uint32)
        Vq = np.stack([Vu[:, 0], Vu[:, 1], np.round(Vu[:, 2] * 65535)], 1).astype(np.uint16)
        with open(OUT + f'{nombre}.bin', 'wb') as f: f.write(Vq.tobytes()); f.write(T.astype(np.uint16).tobytes())
        geo['cuerpo'] = dict(x0=int(x0), y0=int(y0), w=int(w), h=int(h), grosor=float(dmax * cfg['grosor']), nv=len(Vu), nt=len(T))
    # punto de amarre: lo más a la derecha de lo visible
    ys, xs = np.where(suave > .5); i = np.argmax(xs); geo['amarre'] = cfg.get('amarre') or [int(xs[i]), int(ys[i])]  # donde va la línea: argolla real de cada señuelo
    if vis:
        v = (im * .35).astype(np.uint8); v[a_lam > 80] = (0, 0, 255); v[cuerpo > 0] = (im[cuerpo > 0] * .5 + np.array([0, 90, 0])).astype(np.uint8)
        cv2.circle(v, tuple(geo['amarre']), 8, (0, 255, 255), 3)
        cv2.imwrite(f'/tmp/vis-{nombre}.jpg', cv2.resize(v, (448, int(448 * H / W))))
    return geo
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    todos = {}
    for nombre, cfg in CFG.items():
        todos[nombre] = procesar(nombre, cfg, vis=True)
    from PIL import Image
    for nombre, g in todos.items():
        if 'cuerpo' in g:
            from PIL import ImageEnhance
            im_ = Image.open(f'/tmp/{nombre}-cuerpo.png').convert('RGB')
            vivo = ImageEnhance.Contrast(ImageEnhance.Color(im_).enhance(1.28)).enhance(1.06)
            vivo.save(OUT + f'{nombre}-cuerpo.webp', quality=88, method=6)
            # mapa de brillo: zonas de lámina plateada u holográfica (claras y poco saturadas) reflejan como metal
            hsv = cv2.cvtColor(np.array(im_)[:, :, ::-1], cv2.COLOR_BGR2HSV).astype(np.float32)
            m = np.clip((hsv[:, :, 2] - 120) / 100, 0, 1) * np.clip(1 - (hsv[:, :, 1] - 60) / 120, 0, 1)
            m = cv2.GaussianBlur(m, (0, 0), 1.5)
            Image.fromarray((m * 255).astype(np.uint8)).save(OUT + f'{nombre}-brillo.webp', quality=85)
        if 'lam' in g: Image.open(f'/tmp/{nombre}-lam.png').save(OUT + f'{nombre}-lam.webp', quality=88, method=6)
        for p_ in g['piezas']: Image.open(f'/tmp/{p_["f"]}.png').save(OUT + f'{p_["f"]}.webp', quality=88, method=6)
    json.dump(todos, open(OUT + 'senuelos.json', 'w'), separators=(',', ':'))
    print('ok', len(todos))
