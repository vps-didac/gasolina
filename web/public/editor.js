// Editor de perfiles: ayuda a escribir perfiles/<apodo>.toml y lo entrega como texto para un agente
// o para GitHub. No guarda nada: los cambios siguen entrando por PR. Se carga solo al abrirlo.
// Las reglas son las de updater/perfiles.py, que es quien las comprueba de verdad.
(() => {
const REPO = "https://github.com/vps-didac/gasolina", MAXIMO = 3;
const CARBURANTES = ["gasolina 95", "gasóleo A"], IDIOMAS = { es: "Castellano", gl: "Galego" };
const RESERVADOS = ["historial", "gasolineras", "municipios", "healthz", "principal"];
const PROVINCIAS = ("Álava,Albacete,Alicante,Almería,Ávila,Badajoz,Baleares,Barcelona,Burgos,Cáceres,Cádiz,Castellón,Ciudad Real," +
  "Córdoba,A Coruña,Cuenca,Girona,Granada,Guadalajara,Gipuzkoa,Huelva,Huesca,Jaén,León,Lleida,La Rioja,Lugo,Madrid,Málaga,Murcia," +
  "Navarra,Ourense,Asturias,Palencia,Las Palmas,Pontevedra,Salamanca,Santa Cruz de Tenerife,Cantabria,Segovia,Sevilla,Soria," +
  "Tarragona,Teruel,Toledo,Valencia,Valladolid,Bizkaia,Zamora,Zaragoza,Ceuta,Melilla").split(",");
const E = {
  es: { editar:"Editar esta página", nueva:"Hazte tu página", intro:"Elige lo que quieras y pide el cambio al final. Se publica cuando se acepta.",
        apodo:"Apodo", apodoAyuda:"Minúsculas sin tildes, números y guiones. Es público: mejor un apodo que tu nombre.", idioma:"Idioma", carb:"Carburante",
        munis:"Municipios, de 1 a 3", muniBusca:"Buscar municipio", gas:"Gasolineras, hasta 3", gasAyuda:"Si no pones ninguna, sale la más barata de cada municipio.",
        gasBusca:"Buscar por marca, calle o municipio", gasAntes:"Elige antes un municipio", clubes:"Descuentos", tengo:n=>`Tengo ${n}`, quitar:n=>`Quitar ${n}`, nada:"Ninguna coincide.",
        copiar:"Copiar para mi agente", copiado:"Copiado", gitEditar:"Editar en GitHub", gitNueva:"Crear en GitHub", enviar:"Enviar",
        ayudaEditar:"Con un agente (Claude u otro): pega el texto y abrirá la PR. En GitHub: el archivo ya va copiado, sustituye todo el contenido y pega.",
        ayudaNueva:"Con un agente (Claude u otro): pega el texto y abrirá la PR. En GitHub: se abre con el archivo ya escrito.",
        sin:"¿Sin agente ni GitHub? Pulsa Enviar y mándaselo a quien te pasó esta web.", ver:"Ver el archivo", reglas:"Todas las reglas",
        falta:{ apodo:"Falta un apodo válido.", munis:"Falta al menos un municipio." }, error:"No se han podido cargar las listas",
        pide:(n, f) => `En ${REPO} abre una PR que ${n ? "añada" : "cambie"} solo el archivo perfiles/${f}.toml, para que quede exactamente así:` , reglasTxt:"No toques ningún otro archivo. Las reglas están en perfiles/README.md." },
  gl: { editar:"Editar esta páxina", nueva:"Fai a túa páxina", intro:"Escolle o que queiras e pide o cambio ao final. Publícase cando se acepta.",
        apodo:"Alcume", apodoAyuda:"Minúsculas sen tiles, números e guións. É público: mellor un alcume ca o teu nome.", idioma:"Idioma", carb:"Carburante",
        munis:"Concellos, de 1 a 3", muniBusca:"Buscar concello", gas:"Gasolineiras, ata 3", gasAyuda:"Se non pos ningunha, sae a máis barata de cada concello.",
        gasBusca:"Buscar por marca, rúa ou concello", gasAntes:"Escolle antes un concello", clubes:"Descontos", tengo:n=>`Teño ${n}`, quitar:n=>`Quitar ${n}`, nada:"Ningunha coincide.",
        copiar:"Copiar para o meu axente", copiado:"Copiado", gitEditar:"Editar en GitHub", gitNueva:"Crear en GitHub", enviar:"Enviar",
        ayudaEditar:"Cun axente (Claude ou outro): pega o texto e abrirá a PR. En GitHub: o ficheiro xa vai copiado, substitúe todo o contido e pega.",
        ayudaNueva:"Cun axente (Claude ou outro): pega o texto e abrirá a PR. En GitHub: ábrese co ficheiro xa escrito.",
        sin:"Sen axente nin GitHub? Preme Enviar e mándallo a quen che pasou esta web.", ver:"Ver o ficheiro", reglas:"Todas as regras",
        falta:{ apodo:"Falta un alcume válido.", munis:"Falta polo menos un concello." }, error:"Non se puideron cargar as listas",
        pide:(n, f) => `En ${REPO} abre unha PR que ${n ? "engada" : "cambie"} só o ficheiro perfiles/${f}.toml, para que quede exactamente así:`, reglasTxt:"Non toques ningún outro ficheiro. As regras están en perfiles/README.md." },
};

const cache = {};
const json = ruta => cache[ruta] ??= fetch(ruta).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
  .catch(e => { delete cache[ruta]; throw e; });

// "Pinto" o "Sada, Navarra" -> número de provincia
function provinciaDe(municipio, lista) {
  const [nombre, prov] = municipio.split(",").map(s => plano(s.trim()));
  const clave = Object.keys(lista).find(m => plano(m) === nombre);
  return (lista[clave] || []).find(p => !prov || plano(PROVINCIAS[p - 1]) === prov);
}

function toml(s) {
  const q = JSON.stringify;
  let t = `idioma     = ${q(s.idioma)}\ncarburante = ${q(s.carburante)}\nmunicipios = [${s.municipios.map(q).join(", ")}]\n`;
  if (s.gasolineras.length) {
    if (s.gasolineras.some(g => g.clave)) t += `\n# "clave" es el nombre que usa el widget: no cambiar.`;
    t += `\ngasolineras = [\n` + s.gasolineras.map(g => "  { " + ["id", "clave", "nombre", "mapa"].filter(k => g[k]).map(k => `${k} = ${q(g[k])}`).join(", ") + " },\n").join("") + `]\n`;
  }
  if (s.clubes.length) t += `\nclubes = [${s.clubes.map(q).join(", ")}]\n`;
  return t;
}

window.abrirEditor = async nueva => {
  const X = E[data.idioma] || E.es, dlg = document.getElementById("editor"), p = data.perfil;
  nueva = nueva || !p;
  const s = nueva ? { apodo: "", idioma: data.idioma || "es", carburante: p?.carburante || CARBURANTES[0], municipios: [], gasolineras: [], clubes: [] }
                  : { ...structuredClone(p), apodo: p.nombre };
  const nombres = Object.fromEntries(Object.values(data.estaciones || {}).map(e => [e.id, e.nombre]));   // para enseñarlas; no va al archivo
  const opciones = (o, sel) => Object.entries(o).map(([v, t]) => `<option value="${esc(v)}" ${v === sel ? "selected" : ""}>${esc(t)}</option>`).join("");

  dlg.innerHTML = `<header><div><h2>${esc(nueva ? X.nueva : X.editar)}</h2><div class="sub gray">${esc(X.intro)}</div></div><button class="btn" data-x>${esc(L.cerrar)}</button></header>
    ${nueva ? `<label class="campo"><span>${esc(X.apodo)}</span><input type="text" id="e-apodo" autocapitalize="none" autocorrect="off" spellcheck="false" autocomplete="off" maxlength="30"><small>${esc(X.apodoAyuda)}</small></label>` : ""}
    <div class="dos"><label class="campo"><span>${esc(X.carb)}</span><select id="e-carb">${opciones(Object.fromEntries(CARBURANTES.map(c => [c, c])), s.carburante)}</select></label>
    <label class="campo"><span>${esc(X.idioma)}</span><select id="e-idioma">${opciones(IDIOMAS, s.idioma)}</select></label></div>
    <div class="campo"><span>${esc(X.munis)}</span><div class="fichas" id="e-munis"></div><input class="buscar" type="search" id="e-muni" autocomplete="off" placeholder="${esc(X.muniBusca)}" aria-label="${esc(X.muniBusca)}"><div class="sug" id="e-muni-sug"></div></div>
    <div class="campo"><span>${esc(X.gas)}</span><div class="fichas" id="e-gas"></div><input class="buscar" type="search" id="e-gasol" autocomplete="off" aria-label="${esc(X.gasBusca)}"><div class="sug" id="e-gasol-sug"></div><small>${esc(X.gasAyuda)}</small></div>
    <div class="campo"><span>${esc(X.clubes)}</span>${CLUBES.map(c => `<label class="club"><input type="checkbox" value="${c.id}" ${s.clubes.includes(c.id) ? "checked" : ""}><span><b>${esc(X.tengo(c.nombre))}</b></span></label>`).join("")}</div>
    <details><summary>${esc(X.ver)}</summary><pre id="e-toml"></pre></details>
    <p class="err" id="e-falta" hidden></p>
    <div class="acciones"><button class="btn ppal" id="e-copiar">${esc(X.copiar)}</button><a class="btn" id="e-git" target="_blank" rel="noopener">${esc(nueva ? X.gitNueva : X.gitEditar)}</a>${navigator.share ? `<button class="btn" id="e-enviar">${esc(X.enviar)}</button>` : ""}</div>
    <p class="meta">${esc(nueva ? X.ayudaNueva : X.ayudaEditar)}${navigator.share ? " " + esc(X.sin) : ""} <a href="${REPO}/blob/main/perfiles/README.md" target="_blank" rel="noopener" style="text-decoration:underline">${esc(X.reglas)}</a></p>`;
  const $ = id => dlg.querySelector("#e-" + id);

  const falta = () => !/^[a-z0-9][a-z0-9-]{1,29}$/.test(s.apodo) || (nueva && RESERVADOS.includes(s.apodo)) ? X.falta.apodo : !s.municipios.length ? X.falta.munis : "";
  const mensaje = () => `${X.pide(nueva, s.apodo)}\n\n\`\`\`toml\n${toml(s)}\`\`\`\n\n${X.reglasTxt}`;
  const copiar = texto => navigator.clipboard?.writeText(texto) ?? Promise.reject();
  // Devuelve true si se puede pedir; si no, dice qué falta.
  const listo = () => { const f = falta(); $("falta").hidden = !f; $("falta").textContent = f; return !f; };

  function pintar() {
    const fichas = (el, lista, texto, quitar) => {
      el.innerHTML = lista.map((v, i) => `<button class="ficha" data-i="${i}" aria-label="${esc(X.quitar(texto(v)))}">${esc(texto(v))} <span aria-hidden="true">×</span></button>`).join("");
      el.querySelectorAll("button").forEach(b => b.onclick = () => { quitar(+b.dataset.i); pintar(); });
    };
    fichas($("munis"), s.municipios, m => m, i => s.municipios.splice(i, 1));
    fichas($("gas"), s.gasolineras, g => `${g.nombre || nombres[g.id] || "Nº"} (${g.id})`, i => s.gasolineras.splice(i, 1));
    $("muni").hidden = s.municipios.length >= MAXIMO;
    $("gasol").hidden = s.gasolineras.length >= MAXIMO;
    $("gasol").disabled = !s.municipios.length;
    $("gasol").placeholder = s.municipios.length ? X.gasBusca : X.gasAntes;
    $("toml").textContent = toml(s);
    $("git").href = nueva ? `${REPO}/new/main/perfiles?filename=${encodeURIComponent(s.apodo + ".toml")}&value=${encodeURIComponent(toml(s))}` : `${REPO}/edit/main/perfiles/${s.apodo}.toml`;
    if (!$("falta").hidden) listo();
  }

  // Buscador con sugerencias. `buscar(texto)` devuelve [{texto, detalle, elegir}].
  function sugerir(campo, caja, buscar) {
    campo.oninput = async () => {
      const q = plano(campo.value.trim());
      if (q.length < 2) { caja.innerHTML = ""; return; }
      let r;
      try { r = await buscar(q); } catch (e) { caja.innerHTML = `<div class="err">${esc(X.error)} (${esc(e.message)}).</div>`; return; }
      if (q !== plano(campo.value.trim())) return;   // se ha seguido escribiendo
      caja.innerHTML = r.slice(0, 8).map((o, i) => `<button data-i="${i}"><b>${esc(o.texto)}</b><small>${esc(o.detalle)}</small></button>`).join("") || `<small>${esc(X.nada)}</small>`;
      caja.querySelectorAll("button").forEach(b => b.onclick = () => { r[b.dataset.i].elegir(); campo.value = ""; caja.innerHTML = ""; pintar(); });
    };
  }
  sugerir($("muni"), $("muni-sug"), async q => {
    const lista = await json("/municipios.json");
    return Object.entries(lista).filter(([m]) => plano(m).includes(q))
      .sort(([a], [b]) => plano(b).startsWith(q) - plano(a).startsWith(q) || a.localeCompare(b))
      .flatMap(([m, ps]) => ps.map(prov => ({ m: ps.length > 1 ? `${m}, ${PROVINCIAS[prov - 1]}` : m, prov })))
      .filter(({ m }) => !s.municipios.includes(m))
      .map(({ m, prov }) => ({ texto: m, detalle: PROVINCIAS[prov - 1], elegir: () => s.municipios.push(m) }));
  });
  sugerir($("gasol"), $("gasol-sug"), async q => {
    // Se buscan en toda la provincia: pueden estar fuera de los municipios elegidos.
    const lista = await json("/municipios.json");
    const provs = [...new Set(s.municipios.map(m => provinciaDe(m, lista)).filter(Boolean))];
    const todas = (await Promise.all(provs.map(n => json(`/gasolineras/${n}.json`)))).flatMap(o => Object.entries(o).flatMap(([m, gs]) => gs.map(g => ({ ...g, m }))));
    const palabras = q.split(/\s+/), mios = s.municipios.map(m => plano(m.split(",")[0]));
    return todas.filter(g => !s.gasolineras.some(x => x.id === g.id) && palabras.every(w => plano(`${g.rotulo} ${g.direccion} ${g.m} ${g.id}`).includes(w)))
      .sort((a, b) => mios.includes(plano(b.m)) - mios.includes(plano(a.m)))
      .map(g => ({ texto: `${title(g.rotulo)} · ${g.m}`, detalle: `${title(g.direccion)} · nº ${g.id}`,
                   elegir: () => { nombres[g.id] = `${title(g.rotulo)} · ${g.m}`; s.gasolineras.push({ id: g.id }); } }));
  });

  if (nueva) $("apodo").oninput = e => { s.apodo = e.target.value.trim(); pintar(); };
  $("carb").onchange = e => { s.carburante = e.target.value; pintar(); };
  $("idioma").onchange = e => { s.idioma = e.target.value; pintar(); };
  dlg.querySelectorAll(".club input").forEach(c => c.onchange = () => { s.clubes = [...dlg.querySelectorAll(".club input:checked")].map(x => x.value); pintar(); });
  $("copiar").onclick = async e => {
    if (!listo()) return;
    const b = e.currentTarget;
    try { await copiar(mensaje()); b.textContent = X.copiado; setTimeout(() => b.textContent = X.copiar, 2000); }
    catch { dlg.querySelector("details").open = true; $("toml").textContent = mensaje(); getSelection().selectAllChildren($("toml")); }   // sin permiso: seleccionado para copiar a mano
  };
  $("git").onclick = e => { if (!listo()) return e.preventDefault(); if (!nueva) copiar(toml(s)).catch(() => {}); };
  if ($("enviar")) $("enviar").onclick = () => { if (listo()) navigator.share({ text: mensaje() }).catch(() => {}); };
  dlg.querySelector("[data-x]").onclick = () => dlg.close();
  pintar();
  dlg.showModal();
};
})();
