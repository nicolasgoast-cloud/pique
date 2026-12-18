# Sticker de Pique con QR real a app.alpique.cl/qr (troquelado con borde crema).
# Medida final: 9 x 12 cm a 600 dpi, más 3 mm de sangrado alrededor del corte.
import cairocffi as cairo, qrcode, numpy as np, io, math
from PIL import Image, ImageDraw, ImageFilter

DPI = 600; MM = DPI / 25.4
W, H = round(90 * MM), round(135 * MM)
SANG = round(3 * MM)
CREMA = (0xED / 255, 0xE6 / 255, 0xD6 / 255); NEGRO = (0x12 / 255, 0x12 / 255, 0x10 / 255)
AZUL = (0x4F / 255, 0xB6 / 255, 0xF0 / 255)
URL = 'https://app.alpique.cl/qr'

def forma(ctx, x, y, w, h, r_card, cx, cy, rc):
    """Silueta: tarjeta redondeada + círculo del logo que sobresale arriba."""
    ctx.new_path()
    ctx.arc(cx, cy, rc, 0, 2 * math.pi)
    ctx.new_sub_path()
    ctx.move_to(x + r_card, y); ctx.line_to(x + w - r_card, y)
    ctx.arc(x + w - r_card, y + r_card, r_card, -math.pi / 2, 0); ctx.line_to(x + w, y + h - r_card)
    ctx.arc(x + w - r_card, y + h - r_card, r_card, 0, math.pi / 2); ctx.line_to(x + r_card, y + h)
    ctx.arc(x + r_card, y + h - r_card, r_card, math.pi / 2, math.pi); ctx.line_to(x, y + r_card)
    ctx.arc(x + r_card, y + r_card, r_card, math.pi, 3 * math.pi / 2); ctx.close_path()

def hacer(marca_corte=False):
    TW, TH = W + 2 * SANG, H + 2 * SANG
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); ctx = cairo.Context(sup)
    ctx.translate(SANG, SANG)
    borde = 3.2 * MM                     # borde crema del troquel
    rc = 25 * MM                          # radio del círculo del logo
    cx, cy = W / 2, rc + borde
    cardx, cardy, cardw, cardh = borde, cy + rc * .5, W - 2 * borde, H - (cy + rc * .5) - borde
    # 1) silueta crema (borde del troquel), extendida por el sangrado
    ctx.save(); ctx.set_source_rgb(*CREMA)
    forma(ctx, cardx - borde, cardy - borde, cardw + 2 * borde, cardh + 2 * borde, 9 * MM + borde, cx, cy, rc + borde)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING); ctx.fill(); ctx.restore()
    # 2) tarjeta negra
    ctx.save(); ctx.set_source_rgb(*NEGRO)
    forma(ctx, cardx, cardy, cardw, cardh, 9 * MM, cx, cy, rc); ctx.set_fill_rule(cairo.FILL_RULE_WINDING); ctx.fill(); ctx.restore()
    # 3) curvas de profundidad suaves en la tarjeta (del propio logo, ampliadas y tenues)
    logo = Image.open('/home/claude/sticker/logo.png').convert('RGB')
    from skimage import measure
    rng = np.random.default_rng(7); g = rng.normal(size=(18, 12))
    import cv2
    campo = cv2.resize(g, (240, 360), interpolation=cv2.INTER_CUBIC); campo = cv2.GaussianBlur(campo, (0, 0), 14)
    yy = np.linspace(0, 1, 360)[:, None]; campo = campo + yy * 1.2
    ctx.save(); forma(ctx, cardx, cardy, cardw, cardh, 9 * MM, cx, cy, rc); ctx.clip()
    sx, sy = cardw / 239, cardh / 359
    niveles = np.linspace(campo.min(), campo.max(), 46)
    for k, nv in enumerate(niveles):
        for c in measure.find_contours(campo, nv):
            if len(c) < 8: continue
            ctx.move_to(cardx + c[0, 1] * sx, cardy + c[0, 0] * sy)
            for yv, xv in c[1:]: ctx.line_to(cardx + xv * sx, cardy + yv * sy)
        t = k / len(niveles)
        ctx.set_source_rgba(.31, .71, .94, .10 + .12 * t); ctx.set_line_width(.32 * MM); ctx.stroke()
    ctx.restore()
    # 4) logo circular (recorte del círculo de curvas)
    lr = logo.resize((int(2 * rc), int(2 * rc)), Image.LANCZOS)
    mask = Image.new('L', lr.size, 0); ImageDraw.Draw(mask).ellipse((0, 0, lr.size[0] - 1, lr.size[1] - 1), fill=255)
    lr = lr.convert('RGBA'); lr.putalpha(mask)
    buf = io.BytesIO(); lr.save(buf, 'PNG'); buf.seek(0)
    li = cairo.ImageSurface.create_from_png(buf)
    ctx.save(); ctx.arc(cx, cy, rc, 0, 2 * math.pi); ctx.clip(); ctx.set_source_surface(li, cx - rc, cy - rc); ctx.paint(); ctx.restore()
    # 5) texto
    ctx.select_font_face('Michroma', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    def texto(t, y, tam, col, esp=0):
        ctx.set_font_size(tam); ctx.set_source_rgb(*col)
        ws = [ctx.text_extents(ch)[4] for ch in t]; total = sum(ws) + esp * (len(t) - 1)
        x = cx - total / 2
        for ch, w_ in zip(t, ws): ctx.move_to(x, y); ctx.show_text(ch); x += w_ + esp
    y0 = cy + rc + 9.8 * MM
    texto('PIQUE', y0, 9.2 * MM, CREMA, esp=1.6 * MM)
    # 6) QR real, crema con módulos negros, esquinas redondeadas
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=0); q.add_data(URL); q.make(fit=True)
    M = np.array(q.get_matrix(), bool); n = M.shape[0]
    lado = 44 * MM; qx, qy = cx - lado / 2, y0 + 6.2 * MM
    zona = 3.2 * MM
    ctx.save(); ctx.set_source_rgb(*CREMA)
    r = 3.5 * MM; X, Y, L = qx - zona, qy - zona, lado + 2 * zona
    ctx.new_path(); ctx.arc(X + L - r, Y + r, r, -math.pi / 2, 0); ctx.arc(X + L - r, Y + L - r, r, 0, math.pi / 2); ctx.arc(X + r, Y + L - r, r, math.pi / 2, math.pi); ctx.arc(X + r, Y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path(); ctx.fill(); ctx.restore()
    m = lado / n; ctx.set_source_rgb(*NEGRO)
    for j in range(n):
        for i in range(n):
            if M[j, i]: ctx.rectangle(qx + i * m - .3, qy + j * m - .3, m + .6, m + .6)
    ctx.fill()
    # 7) llamado
    y1 = qy + lado + zona + 7.6 * MM
    texto('Escanea e instala gratis', y1, 4.3 * MM, AZUL)
    texto('Hecha en Chile para pescar y cuidar la costa', y1 + 5.6 * MM, 2.6 * MM, (0xD3 / 255, 0xDC / 255, 0xE2 / 255))
    if marca_corte:
        ctx.set_source_rgb(1, 0, 1); ctx.set_line_width(.35 * MM)
        forma(ctx, cardx - borde, cardy - borde, cardw + 2 * borde, cardh + 2 * borde, 9 * MM + borde, cx, cy, rc + borde)
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING); ctx.stroke()
    return sup

for corte, nombre in [(False, 'pique-sticker-qr'), (True, 'pique-sticker-qr-linea-de-corte')]:
    s = hacer(corte); s.write_to_png(f'/home/claude/sticker/{nombre}.png')
    im = Image.open(f'/home/claude/sticker/{nombre}.png'); im.save(f'/home/claude/sticker/{nombre}.png', dpi=(DPI, DPI))
print('ok', W, H)
