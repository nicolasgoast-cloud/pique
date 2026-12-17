# Genera maqueta.html desde index.html, sin tocar la app real.
# Barra: Mapa · Pronóstico · Diario · Caja · Guía. Voy a se fusiona en Pronóstico.
import re
import sys
RUTA = '/home/claude/pique-repo/'
MAQ = 'app' not in sys.argv
s = open(RUTA + 'index.html').read()

def rep(a, b, n=1):
    global s
    assert a in s, 'NO ENCONTRADO: ' + a[:90]
    s = s.replace(a, b, n)

# ---------- Base (solo maqueta): sin analítica ni service worker ----------
if MAQ:
    rep('<script data-goatcounter="https://alpique.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>', '')
    rep("navigator.serviceWorker.register('sw.js')", "Promise.reject(0)")
    rep('<meta name="viewport"', '<meta name="robots" content="noindex"><meta name="viewport"')
    rep('<main class="wrap">', '<div class="maq-banda"><span>Maqueta del nuevo Pique. La app real no cambia.</span><a href="/">Volver a Pique</a></div>\n<main class="wrap">')


# ---------- Pronóstico: días arriba, tarjeta del día, rueda ----------
rep("""${frase ? `<p class="frase-mom">${frase}</p>` : ''}<div class="hoy-res solo-btn">""",
    """${frase ? `<p class="frase-mom">${frase}</p>` : ''}`; $('#hoy-acc').innerHTML = `<div class="hoy-res solo-btn">""")
rep('<div id="hoy-consejo"></div>\n    <div class="dias" id="dias" role="group" aria-label="Elegir día"></div>',
    '<div class="dias" id="dias" role="group" aria-label="Elegir día"></div>\n    <div id="mejor-dia"></div>')
rep('    <div class="grid-hoy">\n      <div class="panel" id="p-puntaje"></div>\n      <div class="panel" id="p-reloj"></div>',
    '    <div class="grid-hoy">\n      <div class="panel" id="p-puntaje"></div>\n      <div class="panel" id="p-reloj"></div>\n      <div class="ancho" id="hoy-acc"></div>\n      <div class="ancho" id="hoy-consejo"></div>')
# Lo útil de Voy a (mejores días, especies del mes con El Niño, lugares cerca, normas) pasa al final de Pronóstico
m = re.search(r'  <section class="vista" id="v-voy".*?</section>\n', s, re.S); s = s.replace(m.group(0), '', 1)
m = re.search(r'    <details class="panel plg" id="cal-det">.*?</details>\n', s, re.S); cal = m.group(0); s = s.replace(cal, '', 1)
rep('    <p class="credito-datos">', '    <select id="voy-sel" hidden aria-hidden="true"></select>\n    <div id="voy" class="voy-en-hoy"></div>\n' + cal + '    <p class="credito-datos">')
rep("  if (S.vista === 'voy') renderVoy();\n}", "  renderVoy();\n}")
# Línea "Mejor día de la semana" bajo la franja de días
rep("  const malos = conDatos.filter(x => x.d.peligro);",
    """  const malos = conDatos.filter(x => x.d.peligro);
  { const md = $('#mejor-dia'); if (md) { const top = [...mejores].sort((a, b) => b.d.pts - a.d.pts)[0];
    md.innerHTML = top ? `<button type="button" class="mejor-dia" data-voy-dia="${top.k}"><span class="bola" style="background:${color(ESC_PTS, top.d.pts)};color:${oscuro(color(ESC_PTS, top.d.pts)) ? '#fff' : '#0B1620'}">${top.d.pts}</span><span>Mejor día de la semana: <b>${top.k === hoyClave ? 'hoy' : fmtLargo.format(top.f)}</b>${top.d.ventanas.length ? `, ${top.d.ventanas.map(textoVentana).join(' y ')}` : ''}</span></button>` : ''; } }""")

# Franja de días con colores más intensos
rep('''<button type="button" class="dia-chip${d.estimado ? ' est' : ''}" data-k="${k}"''',
    '''<button type="button" class="dia-chip${d.estimado ? ' est' : ''} n-${d.peligro ? 'pel' : d.pts >= 75 ? 'top' : d.pts >= 50 ? 'med' : 'baj'}" style="--c:${color(ESC_PTS, d.pts)}" data-k="${k}"''')

# Rueda: color continuo según actividad; horas flojas translúcidas
rep("const opHora = v => COL_HORA.find(c => v >= c[0])[3];",
"""const opHora = v => v < 35 ? .45 : v < 50 ? .7 : 1;
const RAMPA_H = [[0, [24, 46, 62]], [35, [27, 74, 112]], [55, [34, 120, 200]], [70, [56, 160, 238]], [82, [92, 196, 255]], [95, [190, 236, 255]]];
const colorRampa = v => { v = Math.max(0, Math.min(100, v)); let i = 0; while (i < RAMPA_H.length - 2 && v > RAMPA_H[i + 1][0]) i++; const [a, ca] = RAMPA_H[i], [b, cb] = RAMPA_H[i + 1], t = Math.max(0, Math.min(1, (v - a) / (b - a))); return 'rgb(' + ca.map((x, k) => Math.round(x + (cb[k] - x) * t)).join(',') + ')'; };""")
rep("""fill="${colorHora(v)}" fill-opacity="${opHora(v)}"${v >= 75 ? ' filter="url(#brillo-h)"' : ''}/>`;""",
    """fill="${colorRampa(v)}" fill-opacity="${opHora(v)}"${v >= 75 ? ' filter="url(#brillo-h)"' : ''}/>`;""")
rep("""<div class="reloj-ley">${COL_HORA.map(c => `<span><i style="background:${c[1]};opacity:${c[3]}"></i>${c[2]} ${c[0] ? (c[0] === 75 ? '(75 o más)' : '(50 a 74)') : '(menos de 50)'}</span>`).join('')}""",
    """<div class="reloj-ley"><span class="ley-rampa">Menos actividad<i style="width:96px;height:8px;border-radius:4px;background:linear-gradient(90deg,${[10, 35, 55, 70, 82, 97].map(colorRampa).join(',')})"></i>Más actividad</span>""")

# ---------- Barra: sin Voy a, con Caja entre Diario y Guía ----------
s = re.sub(r'  <a href="#voy" id="t-voy">.*?</a>\n', '', s, count=1, flags=re.S)
ICONO_CAJA = ('<a href="#caja" id="t-caja"><svg viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">'
  '<defs><clipPath id="c-caja"><path d="M4.5 11h19v10.5a1.5 1.5 0 0 1-1.5 1.5H6a1.5 1.5 0 0 1-1.5-1.5z"/></clipPath></defs>'
  + ''.join(f'<path class="cv" clip-path="url(#c-caja)" d="M0 {y}c4-2.2 8 1.8 12-.2s8-2.2 16 .2"/>' for y in (14, 17.5, 21, 24.5)) +
  '<path class="ol" d="M4.5 11h19v10.5a1.5 1.5 0 0 1-1.5 1.5H6a1.5 1.5 0 0 1-1.5-1.5z"/><path class="ol" d="M4.5 11l2.2-3.5h14.6L23.5 11"/>'
  '<path class="ol" d="M11 7.5V5.5h6v2" stroke-width="1.4"/><path class="ol" d="M4.5 15h19" stroke-width="1.2"/><circle class="sol" cx="14" cy="15" r="1.6"/></svg>Caja</a>\n')
rep('  <a href="#especies" id="t-especies">', '  ' + ICONO_CAJA + '  <a href="#especies" id="t-especies">')

# Rutas: #voy y #nudos y #armados llevan a su nuevo lugar
rep("if (location.hash === '#nudos') { D.sub = 'nudos'; history.replaceState(null, '', location.pathname + location.search + '#diario'); }",
    "if (location.hash === '#nudos' || location.hash === '#armados') { D.sub = location.hash.slice(1); history.replaceState(null, '', location.pathname + location.search + '#caja'); }\n  if (location.hash === '#voy') history.replaceState(null, '', location.pathname + location.search + '#hoy');")
rep("const subG = ['#armados', '#mar', '#cuidar'].find(h => location.hash === h);", "const subG = ['#mar', '#cuidar'].find(h => location.hash === h);")
rep("const v = subG ? 'especies' : ['hoy', 'voy', 'mapa', 'diario', 'especies'].find(n => location.hash === '#' + n) || 'mapa';",
    "const v = subG ? 'especies' : ['hoy', 'mapa', 'diario', 'caja', 'especies'].find(n => location.hash === '#' + n) || 'mapa';")
rep("document.querySelectorAll('.vista').forEach(s => s.classList.toggle('activa', s.id === 'v-' + v));",
    "document.querySelectorAll('.vista').forEach(s => s.classList.toggle('activa', s.id === 'v-' + (v === 'caja' ? 'diario' : v))); $('#v-diario').classList.toggle('modo-caja', v === 'caja');")
rep("if (v === 'diario') { renderDiario(); $('#licencia').innerHTML = panelLicencia(); }",
    "if (v === 'diario' || v === 'caja') { renderDiario(); $('#licencia').innerHTML = panelLicencia(); }\n  S.tabNav = false;")
rep("  $('#dias').addEventListener('click', e =>", "  document.querySelector('.tabs').addEventListener('click', e => { if (e.target.closest('a')) S.tabNav = true; });\n  $('#dias').addEventListener('click', e =>")
rep("  if (v === 'voy') renderVoy();\n", "")

# ---------- Diario y Caja comparten vista, con sus propias secciones ----------
rep("  const subs = [['capturas', 'Capturas'], ['caja', 'Caja y álbum'], ['nudos', 'Nudos'], ['stats', 'Estadísticas'], ['amigos', `Amigos${nAm ? ` (${nAm})` : ''}`], ['mas', 'Respaldo y licencia']];",
    """  { const ga = $('#g-armados'); if (ga && ga.closest('#diario')) $('#g-mar').before(ga); }
  const enCaja = S.vista === 'caja';
  const subs = enCaja ? [['caja', 'Señuelos y álbum'], ['nudos', 'Nudos'], ['armados', 'Armados']] : [['capturas', 'Capturas'], ['stats', 'Estadísticas'], ['amigos', `Amigos${nAm ? ` (${nAm})` : ''}`], ['mas', 'Respaldo y licencia']];
  if (!subs.some(x => x[0] === sub)) { const otra = ['caja', 'nudos', 'armados'].includes(sub) ? '#caja' : '#diario'; if (D.sub && !S.tabNav && location.hash !== otra) { location.hash = otra; return; } D.sub = subs[0][0]; return renderDiario(); }""")
rep("  const sub = D.sub || 'capturas';", "  const sub = D.sub || (S.vista === 'caja' ? 'caja' : 'capturas');")
rep("""  const cab = `<div class="diario-cab"><div><h2>Diario del pescador</h2>""",
    """  const cab = enCaja ? `<div class="diario-cab"><div><h2>Caja de pesca</h2><p>Tus señuelos, los nudos y cómo armar la línea para cada pez.</p></div></div>
    <nav class="subtabs" aria-label="Secciones de la caja">${subs.map(([k, t]) => `<button type="button" data-sub="${k}" aria-pressed="${k === sub}">${t}</button>`).join('')}</nav>` : `<div class="diario-cab"><div><h2>Diario del pescador</h2>""")
rep("  if (sub === 'nudos') cuerpo = htmlNudos();", "  if (sub === 'nudos') cuerpo = htmlNudos();\n  if (sub === 'armados') cuerpo = '<div id=\"arm-slot\"></div>';")
# Después de dibujar el Diario, los armados se mueven a la Caja
m = re.search(r"\n(  el\.innerHTML = cab \+ cuerpo[^\n]*\n)", s)
assert m, 'no encontré el innerHTML del diario'
rep(m.group(1), m.group(1) + "  if (sub === 'armados') { const ga = $('#g-armados'), sl = $('#arm-slot'); if (ga && sl) { sl.replaceWith(ga); ga.hidden = false; renderArmados(); if (S.armadoFoco) { const a = $('#arm-' + S.armadoFoco); S.armadoFoco = null; if (a) setTimeout(() => { a.scrollIntoView({ behavior: 'smooth', block: 'start' }); a.classList.add('foco'); setTimeout(() => a.classList.remove('foco'), 2200); }, 80); } } }\n")
# Guía: Peces, Mar y Cuidar
rep('<button type="button" data-guia="armados" aria-pressed="false">Armados</button>', '')
rep("const ig = e.target.closest('[data-ir-guia]'); if (ig) { S.guia = ig.dataset.irGuia;",
    "const ig = e.target.closest('[data-ir-guia]'); if (ig && ig.dataset.irGuia === 'armados') { if (!$('#hoja').hidden) cerrarHoja(); D.sub = 'armados'; if (ig.dataset.irArmado) S.armadoFoco = ig.dataset.irArmado; if (location.hash === '#caja') renderDiario(); else location.hash = '#caja'; return; } if (ig) { S.guia = ig.dataset.irGuia;")

# ---------- Mapa más limpio al abrir ----------
rep("const mejores = new Set([...S.resMapa].filter(x => !x.d.estimado && !x.d.peligro && !x.l.mio).sort((a, b) => b.d.pts - a.d.pts).slice(0, 4).map(x => x.l.id));",
    "const mejores = new Set([...S.resMapa].filter(x => !x.d.estimado && !x.d.peligro && !x.l.mio).sort((a, b) => b.d.pts - a.d.pts).slice(0, 2).map(x => x.l.id));")
rep("  for (const { l, d } of res) {\n    const c = color(ESC_PTS, d.pts);",
    "  const topMapa = new Set([...res].filter(x => !x.d.peligro).sort((a, b) => b.d.pts - a.d.pts).slice(0, 3).map(x => x.l.id));\n  mapa.getContainer().classList.toggle('lejos', mapa.getZoom() < 11); if (!mapa._lejos) { mapa._lejos = 1; mapa.on('zoomend', () => mapa.getContainer().classList.toggle('lejos', mapa.getZoom() < 11)); }\n  for (const { l, d } of res) {\n    const c = color(ESC_PTS, d.pts);")
rep('''html: `<div class="punto-n" style="background:${c}''', '''html: `<div class="punto-n${topMapa.has(l.id) || l.id === S.lugar || l.mio ? ' top' : ''}" style="background:${c}''')

rep('activo de toda la app (Pronóstico y Voy a)', 'activo de toda la app (Mapa y Pronóstico)')
# ---------- Estilos ----------
rep('</head>', '''<style>
/*maq*/.maq-banda{position:sticky;top:0;z-index:40;background:#F2B33D;color:#1B1405;font:600 13px/1.3 system-ui,sans-serif;padding:8px 14px;display:flex;justify-content:space-between;gap:10px;align-items:center}
/*maq*/.maq-banda a{color:#1B1405;font-weight:800}
#hoy-acc>.hoy-res{margin-top:0}
.dia-chip.n-top{background:color-mix(in srgb,var(--c) 30%,transparent);border-color:var(--c);box-shadow:0 0 10px color-mix(in srgb,var(--c) 45%,transparent)}
.dia-chip.n-top .dp{height:6px}
.dia-chip.n-med{border-color:color-mix(in srgb,var(--c) 60%,transparent)}
.dia-chip.n-baj{opacity:.55}
.dia-chip.n-pel{opacity:.7}
.mejor-dia{display:flex;gap:10px;align-items:center;width:100%;background:none;border:0;color:var(--texto);font:inherit;font-size:14.5px;text-align:left;padding:0 2px 12px;cursor:pointer}
.mejor-dia .bola{flex:0 0 30px;height:30px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:13px}
.voy-en-hoy{display:grid;gap:12px;margin-top:12px}
.voy-en-hoy>.panel{margin:0}
#v-diario.modo-caja #licencia,#v-diario.modo-caja .tema-fila{display:none}
.lejos .punto-n:not(.top){width:12px;height:12px;font-size:0;border-width:1.5px;opacity:.85;transform:translate(5px,5px)}
.lejos .punto-n:not(.top) .punto-com{display:none}
</style>
</head>''')

# ---------- v3: resumen del día bajo el mapa; Pronóstico abre con la rueda ----------
rep('    <div id="hoy-res"></div>\n    <div class="dias" id="dias" role="group" aria-label="Elegir día"></div>\n    <div id="mejor-dia"></div>\n',
    '    <div class="pro-cab" id="pro-cab"></div>\n    <div class="dias dias-chico" id="dias2" role="group" aria-label="Elegir día"></div>\n')
rep('      <div class="panel" id="p-puntaje"></div>\n      <div class="panel" id="p-reloj"></div>', '      <div class="panel" id="p-reloj"></div>')
rep('    <div class="map-acc" id="map-acc"></div>',
    '    <div class="map-acc" id="map-acc"></div>\n    <div class="mapa-res"><div id="hoy-res"></div><div class="dias" id="dias" role="group" aria-label="Elegir día"></div><div id="mejor-dia"></div><div class="panel" id="p-puntaje"></div></div>')
rep("renderDias(); renderPuntaje(d);",
    "renderDias(); { const d2 = $('#dias2'); if (d2) d2.innerHTML = $('#dias').innerHTML; const pc = $('#pro-cab'), lu = lugarActual(); if (pc) pc.innerHTML = `<h2>Hora a hora en ${escH(lu.corto || lu.nombre)}</h2><p>${S.sel === hoyClave ? 'Hoy' : mayus(fmtLargo.format(d.fecha))}: ${d.peligro ? 'no salgas' : veredicto(d.pts).toLowerCase()}${d.ventanas && d.ventanas.length && !d.peligro ? `, mejor ${d.ventanas.map(textoVentana).join(' y ')}` : ''}</p>`; const a2 = $('#dias2 [aria-pressed=\"true\"]'); if (a2 && a2.scrollIntoView && S.vista === 'hoy') a2.scrollIntoView({ inline: 'nearest', block: 'nearest' }); } renderPuntaje(d);")
rep("  $('#dias').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (!b) return; S.sel = b.dataset.k; render(); });",
    "  $('#dias').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (!b) return; S.sel = b.dataset.k; render(); });\n  $('#dias2').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (!b) return; S.sel = b.dataset.k; render(); });")
rep('</style>\n</head>', """.mapa-res{margin:12px 0}
.mapa-res #p-puntaje{margin-top:0}
.pro-cab h2{font-size:24px;font-weight:800;font-stretch:88%;margin:4px 0 2px;color:var(--acento)}
.pro-cab p{margin:0 0 10px;font-size:16px;font-weight:600}
.dias-chico .dia-chip{transform:scale(.92);transform-origin:left center}
</style>
</head>""")

if not MAQ: s = '\n'.join(l for l in s.split('\n') if not l.startswith('/*maq*/'))
open(RUTA + ('maqueta.html' if MAQ else 'index.html'), 'w').write(s)
print('maqueta ok' if MAQ else 'app ok')
