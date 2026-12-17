# Genera maqueta.html (nuevo Pronóstico, Voy a fusionado) desde index.html, sin tocar la app real.
import re
s=open('/home/claude/pique-repo/index.html').read()
def rep(a,b):
    global s; assert a in s, a[:60]; s=s.replace(a,b,1)
# sin analítica ni service worker
rep('<script data-goatcounter="https://alpique.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>','')
rep("navigator.serviceWorker.register('sw.js')","Promise.reject(0)")
rep('<meta name="viewport"','<meta name="robots" content="noindex"><meta name="viewport"')
# separar el botón de registrar y la comunidad del encabezado
rep("""${frase ? `<p class="frase-mom">${frase}</p>` : ''}<div class="hoy-res solo-btn">""","""${frase ? `<p class="frase-mom">${frase}</p>` : ''}`; $('#hoy-acc').innerHTML = `<div class="hoy-res solo-btn">""")
# nuevo orden del Pronóstico
rep('<div id="hoy-consejo"></div>\n    <div class="dias" id="dias" role="group" aria-label="Elegir día"></div>',
    '<div class="dias" id="dias" role="group" aria-label="Elegir día"></div>')
rep('    <div class="grid-hoy">\n      <div class="panel" id="p-puntaje"></div>\n      <div class="panel" id="p-reloj"></div>',
    '    <div class="grid-hoy">\n      <div class="panel" id="p-reloj"></div>\n      <div class="panel" id="p-puntaje"></div>\n      <div class="ancho" id="hoy-acc"></div>\n      <div class="ancho" id="hoy-consejo"></div>')
# el mes completo pasa al final, como enlace secundario
m=re.search(r'    <details class="panel plg" id="cal-det">.*?</details>\n', s, re.S); cal=m.group(0); s=s.replace(cal,'',1)
rep('    <p class="credito-datos">', cal+'    <p class="credito-datos">')
# 4 pestañas: Voy a se fusiona en Pronóstico
s=re.sub(r'  <a href="#voy" id="t-voy">.*?</a>\n','',s,count=1,flags=re.S)
rep("['hoy', 'voy', 'mapa', 'diario', 'especies'].find(n => location.hash === '#' + n)","['hoy', 'mapa', 'diario', 'especies'].find(n => location.hash === '#' + (n === 'hoy' && location.hash === '#voy' ? 'voy' : n)) || (location.hash === '#voy' ? 'hoy' : null)")
css='''<style>
.tabs{grid-template-columns:repeat(4,1fr)!important}
#hoy-acc>.hoy-res{margin-top:0}
.maq-banda{position:sticky;top:0;z-index:40;background:#F2B33D;color:#1B1405;font:600 13px/1.3 system-ui,sans-serif;padding:8px 14px;display:flex;justify-content:space-between;gap:10px;align-items:center}
.maq-banda a{color:#1B1405;font-weight:800}
</style>
</head>'''
rep('</head>',css)
rep('<main','<div class="maq-banda"><span>Maqueta del nuevo Pronóstico. La app real no cambia.</span><a href="/">Volver a Pique</a></div>\n<main')
open('/home/claude/pique-repo/maqueta.html','w').write(s)
print('ok')
# Rueda: color continuo según actividad (más intenso = mejor hora)
s=open('/home/claude/pique-repo/maqueta.html').read()
rep("const opHora = v => COL_HORA.find(c => v >= c[0])[3];",
"""const opHora = v => 1;
const RAMPA_H = [[0, [24, 46, 62]], [35, [27, 74, 112]], [55, [34, 120, 200]], [70, [56, 160, 238]], [82, [92, 196, 255]], [95, [190, 236, 255]]];
const colorRampa = v => { v = Math.max(0, Math.min(100, v)); let i = 0; while (i < RAMPA_H.length - 2 && v > RAMPA_H[i + 1][0]) i++; const [a, ca] = RAMPA_H[i], [b, cb] = RAMPA_H[i + 1], t = Math.max(0, Math.min(1, (v - a) / (b - a))); return 'rgb(' + ca.map((x, k) => Math.round(x + (cb[k] - x) * t)).join(',') + ')'; };""")
rep("""fill="${colorHora(v)}" fill-opacity="${opHora(v)}"${v >= 75 ? ' filter="url(#brillo-h)"' : ''}/>`;""",
    """fill="${colorRampa(v)}"${v >= 75 ? ' filter="url(#brillo-h)"' : ''}/>`;""")
rep("""<div class="reloj-ley">${COL_HORA.map(c => `<span><i style="background:${c[1]};opacity:${c[3]}"></i>${c[2]} ${c[0] ? (c[0] === 75 ? '(75 o más)' : '(50 a 74)') : '(menos de 50)'}</span>`).join('')}""",
    """<div class="reloj-ley"><span class="ley-rampa">Menos actividad<i style="width:96px;height:8px;border-radius:4px;background:linear-gradient(90deg,${[10, 35, 55, 70, 82, 97].map(colorRampa).join(',')})"></i>Más actividad</span>""")
open('/home/claude/pique-repo/maqueta.html','w').write(s)
print('rueda ok')
