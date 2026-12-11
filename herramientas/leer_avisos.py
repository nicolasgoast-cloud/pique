#!/usr/bin/env python3
"""Lee los avisos de marejadas vigentes de la Armada de Chile y actualiza avisos.json.
Solo usa la página pública meteoarmada.directemar.cl y las noticias oficiales de armada.cl.
Si encuentra un aviso que no logra leer completo, termina con error (GitHub avisa por correo)
y no cambia nada."""
import json, re, sys, html, urllib.request, datetime as dt
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/Santiago')
UA = {'User-Agent': 'Mozilla/5.0 (Pique avisos; contacto@alpique.cl)'}
PORTADA = 'https://meteoarmada.directemar.cl/'
ARCHIVO = 'avisos.json'
# Latitud aproximada de los puntos que la Armada usa para delimitar sus avisos (costa continental)
LUGARES = {
    'arica': -18.48, 'iquique': -20.21, 'tocopilla': -22.09, 'mejillones': -23.10, 'antofagasta': -23.65,
    'taltal': -25.40, 'chanaral': -26.35, 'caldera': -27.07, 'huasco': -28.46, 'coquimbo': -29.95,
    'los vilos': -31.91, 'valparaiso': -33.04, 'san antonio': -33.59, 'constitucion': -35.33,
    'golfo de arauco': -37.15, 'lebu': -37.61, 'corral': -39.88, 'faro corona': -41.78,
    'golfo de penas': -47.50, 'paposo': -25.01, 'bahia inglesa': -27.11, 'la serena': -29.90, 'tongoy': -30.25, 'pichidangui': -32.14, 'papudo': -32.51, 'quintero': -32.78, 'pichilemu': -34.39, 'talcahuano': -36.72, 'tome': -36.62, 'mehuin': -39.43, 'puerto montt': -41.47, 'chaiten': -42.92, 'quellon': -43.12, 'puerto aysen': -45.40, 'punta arenas': -53.16, 'cabo de hornos': -55.98,
}
MESES = {'ENE': 1, 'FEB': 2, 'MAR': 3, 'ABR': 4, 'MAY': 5, 'JUN': 6, 'JUL': 7, 'AGO': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DIC': 12}
DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']

def bajar(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read().decode('utf-8', 'replace')

def sin_tildes(t):
    return t.lower().translate(str.maketrans('áéíóúñü', 'aeiounu')).strip()

def texto_plano(h):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', h)
    h = re.sub(r'(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>', '\n', h)
    return [l.strip() for l in html.unescape(re.sub(r'<[^>]+>', ' ', h)).split('\n') if l.strip()]

def lat_de(nombre):
    n = sin_tildes(nombre)
    for k, v in LUGARES.items():
        if k in n: return v
    return None

def fecha(txt, anio):
    m = re.search(r'(\d{1,2})\s+([A-Z]{3})', sin_tildes(txt).upper())
    if not m: return None
    return dt.date(anio, MESES[m.group(2)], int(m.group(1)))

def leer_aviso(url, hoy):
    lineas = texto_plano(bajar(url))
    texto = ' '.join(lineas)
    llegada, hasta, modo = {}, {}, None
    for l in lineas:
        u = sin_tildes(l).upper()
        if 'LLEGARAN A LA COSTA' in u: modo = 'ini'; continue
        if 'SE MANTENDRA HASTA' in u: modo = 'fin'; continue
        if modo and ':' in l:
            zona, cuando = l.split(':', 1)
            if 'HASTA' not in sin_tildes(zona).upper(): continue
            (llegada if modo == 'ini' else hasta)[zona.strip()] = cuando.strip()
        elif modo and l.isupper() is False and len(l) > 60:
            modo = None
    if not llegada or not hasta:
        raise ValueError(f'No encontré las fechas del aviso en {url}')
    picos = [[int(a.split(':')[0]), int(b.split(':')[0])] for a, b in re.findall(r'entre las (\d{1,2}:\d{2}) y (\d{1,2}:\d{2})', texto)]
    direc = re.search(r'marejadas (?:del|con direcci[oó]n del) ([A-ZÁÉÍÓÚa-záéíóú/\-]+)', texto)
    direc = direc.group(1).lower() if direc else None
    avisos = []
    for zona, ini in llegada.items():
        partes = re.split(r'(?i)\s+hasta\s+', zona)
        lats = [lat_de(p) for p in partes]
        fin = next((v for k, v in hasta.items() if sin_tildes(k) == sin_tildes(zona)), None)
        d0, d1 = fecha(ini, hoy.year), fecha(fin or '', hoy.year)
        if None in lats or not d0 or not d1:
            raise ValueError(f'No pude leer la zona o las fechas: "{zona}: {ini}" / "{fin}"')
        if d1 < d0: d1 = d1.replace(year=d1.year + 1)
        h0 = 12 if 'PM' in ini.upper() else 0
        desde = dt.datetime(d0.year, d0.month, d0.day, h0, tzinfo=TZ)
        hasta_ = dt.datetime(d1.year, d1.month, d1.day, 23, 59, tzinfo=TZ)
        cuando = f'{DIAS[d0.weekday()]} {d0.day}' + ('' if d0 == d1 else f' y {DIAS[d1.weekday()]} {d1.day}' if (d1 - d0).days == 1 else f' al {DIAS[d1.weekday()]} {d1.day}')
        horas = ' y '.join(f'entre las {a:02d}:00 y {b:02d}:00' for a, b in picos)
        txt = (f'Oleaje del {direc}' if direc else 'Marejadas') + (f', más fuerte en marea alta, {horas}.' if horas else ', más fuerte en marea alta.')
        avisos.append({
            'id': 'armada-' + url.rstrip('/').split('/')[-1] + '-' + sin_tildes(zona).replace(' ', '-'),
            'tipo': 'marejadas', 'fuente': 'Armada de Chile', 'titulo': 'Aviso oficial de marejadas',
            'zona': re.sub(r'(?i)\bhasta\b', 'hasta', zona.title()), 'latNorte': max(lats), 'latSur': min(lats),
            'desde': desde.isoformat(), 'hasta': hasta_.isoformat(), 'cuando': cuando,
            'texto': txt, 'picos': picos, 'url': url, 'auto': True,
        })
    return avisos

def main():
    ahora = dt.datetime.now(TZ)
    try: actual = json.load(open(ARCHIVO, encoding='utf-8'))
    except Exception: actual = {'avisos': []}
    portada = bajar(PORTADA)
    urls = sorted(set(re.findall(r'https://www\.armada\.cl/aviso-de-marejadas[^"\'\s<>]*', portada)))
    nuevos = []
    for u in urls: nuevos += leer_aviso(u, ahora.date())
    vigentes = lambda a: dt.datetime.fromisoformat(a['hasta']) > ahora
    manuales = [a for a in actual.get('avisos', []) if not a.get('auto') and vigentes(a) and not any(n['url'] == a.get('url') and n['latNorte'] == a.get('latNorte') for n in nuevos)]
    # Si un aviso manual cubre lo mismo que uno leído, queda el leído
    manuales = [a for a in manuales if not any(n['desde'][:10] == a['desde'][:10] and abs(n['latNorte'] - a['latNorte']) < 1 for n in nuevos)]
    lista = manuales + [n for n in nuevos if vigentes(n)]
    salida = {'nota': actual.get('nota', 'Avisos oficiales vigentes.'), 'actualizado': ahora.isoformat(timespec='minutes'), 'avisos': lista}
    if [ {k: v for k, v in a.items()} for a in actual.get('avisos', [])] == lista:
        print('Sin cambios en los avisos.'); return
    json.dump(salida, open(ARCHIVO, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'Avisos vigentes: {len(lista)}'); [print(' -', a['zona'], a['cuando']) for a in lista]

if __name__ == '__main__':
    try: main()
    except Exception as e:
        print('ERROR:', e); sys.exit(1)
