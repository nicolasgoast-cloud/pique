# Caja: "Señuelos más usados" (guía con 3D, sin candados) arriba y "Mis señuelos" (inventario con fotos propias) abajo.
# Sin argumento: genera maqueta.html. Con "app": aplica los mismos cambios a index.html.
import sys
RUTA = '/home/claude/pique-repo/'
MAQ = 'app' not in sys.argv
s = open(RUTA + 'index.html').read()
def rep(a, b, n=1):
    global s
    assert a in s, 'NO ENCONTRADO: ' + a[:90]
    s = s.replace(a, b, n)

if MAQ:
    rep('<script data-goatcounter="https://alpique.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>', '')
    rep("navigator.serviceWorker.register('sw.js')", "Promise.reject(0)")
    rep('<meta name="viewport"', '<meta name="robots" content="noindex"><meta name="viewport"')
    rep('<main class="wrap">', '<div class="maq-banda" style="position:sticky;top:0;z-index:40;background:#F2B33D;color:#1B1405;font:600 13px/1.3 system-ui,sans-serif;padding:8px 14px;display:flex;justify-content:space-between;gap:10px"><span>Maqueta de la nueva Caja. La app real no cambia.</span><a href="/" style="color:#1B1405;font-weight:800">Volver a Pique</a></div>\n<main class="wrap">')

# 1) Guía de señuelos: abierta para todos, siempre con la imagen de calidad
rep("function panelAlbum() {", """function panelGuiaSen() {
  return `<div class="panel" id="p-guia-sen"><h3>Señuelos más usados</h3>
    <p class="nota" style="margin:0 0 8px">Toca uno para verlo en 3D, ver cómo trabaja y qué pez lo ataca en tu zona.</p>
    <div class="album-gal guia">${ALBUM.map(a => { const t = itemsAlbum(a).length; return `<button type="button" class="alb guia${t ? ' tengo' : ''}" data-album="${a.id}" aria-label="${a.n}, ${a.sub}${t ? `, tienes ${t}` : ''}">${silAlbum(a)}<span><b>${a.n}</b><small>${t ? `✓ Tienes ${t}` : a.sub}</small></span></button>`; }).join('')}</div></div>`;
}
function panelAlbum() {""")
rep("  if (sub === 'caja') cuerpo = panelCaja();", "  if (sub === 'caja') cuerpo = panelGuiaSen() + panelCaja();")
# 2) Mis señuelos: el inventario propio, con fotos reales
rep("""  return `<div class="panel" id="p-caja"><h3>Mi caja</h3>
    <p class="nota" style="margin:0 0 10px">Guarda tus señuelos, carnadas y equipos. Al registrar una captura los eliges con un toque, y aquí ves cuántos peces sacaste con cada uno.</p>
    ${panelAlbum()}""",
"""  return `<div class="panel" id="p-caja"><h3>Mis señuelos</h3>
    <p class="nota" style="margin:0 0 10px">Lo que tienes en tu caja de verdad, con tu foto: señuelos, carnadas y equipos. Al registrar una captura los eliges con un toque, y aquí ves cuántos peces sacaste con cada uno.</p>""")
rep("['caja', 'Señuelos y álbum']", "['caja', 'Señuelos']")
# 3) Ficha del señuelo: imagen de calidad + 3D y "cómo trabaja"; tu foto queda en Mis señuelos
a0 = s.index("function abrirAlbum(id) {"); a1 = s.index("/* ---------- Qué tirar hoy")
rep(s[a0:a1], """function abrirAlbum(id, ver3d) {
  const a = ALBUM.find(x => x.id === id); if (!a) return;
  const its = itemsAlbum(a), esp = especiesAlbum(a), peces = its.reduce((n, it) => n + pecesConItem(it), 0);
  abrirHoja(`<div class="sos-cab"><h2 id="hoja-tit" style="color:var(--texto)">${a.n}</h2><button type="button" class="sos-cerrar" data-h="cerrar">Cerrar</button></div>
    <div class="alb-3d" id="alb-3d">${silAlbum(a)}</div>
    <div class="alb-3d-btns" id="alb-3d-btns"><button type="button" class="btn" data-alb3d="girar" data-id="${a.id}">Girar en 3D</button><button type="button" class="btn prim" data-alb3d="nado" data-id="${a.id}">Ver cómo trabaja</button></div>
    ${a.tambien ? `<p class="nota" style="margin:8px 0">También le dicen ${a.tambien}.</p>` : ''}
    <p>${a.que}</p><p><b>Cómo se usa.</b> ${a.rec}</p>
    ${a.nudo ? `<p><b>Cómo atarlo:</b> ${linkNudo(a.nudo)}${a.nudo === 'lazo' ? '. El lazo deja nadar libre al señuelo.' : ''}</p>` : ''}
    <p><b>En tu zona lo atacan:</b> ${esp.length ? esp.join(', ') : 'el grupo aún no lo confirma. Si te funcionó, cuéntanos.'}</p>
    ${its.length ? `<p class="sen-tu">✓ En Mis señuelos: ${its.map(it => escH(textoItem(it))).join('; ')}. ${peces ? `${peces} ${peces === 1 ? 'pez' : 'peces'} en tu diario.` : 'Aún sin capturas con él.'}</p>`
      : `<button type="button" class="btn grande" data-album-tengo="${a.id}" style="width:100%">Lo tengo: agregarlo a Mis señuelos</button>`}`);
  if (ver3d) mostrar3d(a.id, ver3d);
}
// El 3D vive en su propia página (se descarga solo al pedirlo y queda guardado para usarlo sin señal)
function mostrar3d(id, modo) {
  const c = $('#alb-3d'), b = $('#alb-3d-btns'); if (!c) return;
  c.innerHTML = `<iframe src="senuelo-3d.html?embed=1&s=${id}&modo=${modo}" title="Señuelo en 3D" loading="eager" allow="fullscreen"></iframe>`;
  c.classList.add('vivo'); if (b) b.hidden = true;
  contar('senuelo-3d', 'Abrió un señuelo en 3D', true);
}
document.addEventListener('click', e => { const b = e.target.closest('[data-alb3d]'); if (b) mostrar3d(b.dataset.id, b.dataset.alb3d); const v = e.target.closest('[data-alb-ver]'); if (v) { cerrarHoja(); setTimeout(() => abrirAlbum(v.dataset.albVer, 'nado'), 60); } });
""")
# 4) Desde tu señuelo: ver cómo trabaja su tipo
rep("""    ${(() => { const ar = armadosDeItem(it); return ar.length ?""",
    """    ${(() => { const ta = tipoAlbum(it); return ta ? `<button type="button" class="btn prim grande" data-alb-ver="${ta.id}" style="width:100%;margin:4px 0 10px">Ver cómo trabaja (${ta.n})</button>` : ''; })()}
    ${(() => { const ar = armadosDeItem(it); return ar.length ?""")
# 5) Tarjeta del Diario: ya no es un álbum por completar
a0 = s.index("function tarjetaAlbum() {"); a1 = s.index("function abrirAlbum(")
rep(s[a0:a1], """function tarjetaAlbum() {
  const muestra = ['minnow', 'popper', 'slow', 'vinilo', 'cuchara', 'potera'].map(id => ALBUM.find(a => a.id === id)).filter(Boolean);
  return `<button type="button" class="panel alb-tarjeta" data-ir-album><span class="alb-tt"><b>Señuelos en 3D</b><small>${ALBUM.length}</small></span>
    <span class="alb-mini guia">${muestra.map(a => `<span class="si">${silAlbum(a)}</span>`).join('')}</span>
    <span class="nota">Gíralos, mira cómo trabaja cada uno y cuál sirve en tu zona. Está en Caja.</span></button>`;
}
""")
rep(".album-gal{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0}",
    """.album-gal{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0}
.alb.guia{border-style:solid;border-color:rgba(255,255,255,.12);color:var(--suave,#9DB2C0)}.alb.guia b{color:var(--texto)}.alb.guia .alb-ilus{filter:none;opacity:1}
.alb.guia.tengo{border-color:rgba(79,182,240,.45)}.alb.guia.tengo small{color:var(--acento,#4FB6F0);font-weight:600}
.alb-3d{border-radius:14px;overflow:hidden;background:#1B2A35}.alb-3d .alb-ilus{width:100%;filter:none;opacity:1;mix-blend-mode:normal}
.alb-3d.vivo{background:#0C1822}.alb-3d iframe{display:block;width:100%;height:min(520px,72vh);border:0}
.alb-3d-btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0 4px}""")

open(RUTA + ('maqueta.html' if MAQ else 'index.html'), 'w').write(s)
print('maqueta ok' if MAQ else 'app ok')
