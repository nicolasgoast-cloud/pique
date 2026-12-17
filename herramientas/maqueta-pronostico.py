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
