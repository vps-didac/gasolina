const VERSION = new URL(document.currentScript.src).search;   // ?v=…, para cargar editor.js de la misma versión
const TANK = 50;
// Descuentos públicos de cada marca. Si cambian, se cambian solo aquí y les llega a todas las páginas.
const CLUBES = [
  { id: "carrefour", nombre: "Club Carrefour", marca: /carrefour/i, pct: 8 },   // carrefour.es/clubcarrefour, visto el 25/12/2026
];
const T = {
  es: { months:["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"], official:"Dato oficial", nodate:"Sin fecha", refresh:"Actualizar",
        cheapest:"Más barata", bestOf:n=>`El mejor precio de tus ${n}`, perL:"por litro", fill:"Llenar", liters:"litros",
        save:(l,a,n)=>`Con ${l} L ahorras ${a} yendo a ${n}.`, same:"Mismo precio en todas.", byZone:"Las más baratas por zona", mine:"TUYA",
        count:(t,z,m)=>`${t} gasolineras en ${z} · media ${m}`, alert:z=>`Más barata en ${z}:`, alertTail:(a,lejos)=>`(${a} menos por litro que ${lejos ? "la mejor de las tuyas en esa zona" : "tu mejor opción"}).`,
        ok:"Ninguna más barata cerca.", okTail:"Tus gasolineras tienen el mejor precio de la zona.", okMin:"Las más baratas de cada municipio.",
        cambio:q=>`Cambió ${q}`, hoy:h=>`hoy, ${h}`, ayer:"ayer", dias:n=>`hace ${n} días`, alMenos:f=>`Sin cambios desde al menos el ${f}`,
        viejo:n=>`${n} días sin cambiar de precio`, viejoMin:n=>`Al menos ${n} días sin cambiar de precio`, sinDato:f=>`Sin dato nuevo desde el ${f}`,
        evo:"Evolución", evoDe:g=>`Evolución del precio en ${g}`, rangos:["7 días","30 días","1 año","Todo"], cerrar:"Cerrar", mapa:"Ver en el mapa",
        minmax:(a,b)=>`Mínimo ${a} · máximo ${b}`, inicio:f=>`Historial guardado desde el ${f}.`, fecha:"Detectado", precio:"Precio", dif:"Diferencia", primero:"primer dato",
        nohist:"No se ha podido cargar el historial", editar:"Editar esta página", nueva:"Hazte la tuya", widget:"Widget", nodata:"No hay datos todavía",
        desc:"Descuento", tipos:{c:"Céntimos/litro",p:"%",e:"Saldo en €"}, campos:{c:"Céntimos menos por litro",p:"Porcentaje de descuento",e:"Saldo que tienes (€)"}, echar:"Voy a echar", surtidor:"Surtidor", pagas:"Pagas", ahorras:"Ahorras", tesale:"Te sale a", quitar:"Quitar descuento", local:"El descuento se guarda solo en este dispositivo.", conclub:(n,v,p,si)=>si ? `Con ${n}: ${p} €/L` : `Si tienes ${n} (${v} %): ${p} €/L`, tengo:(n,v)=>`Tengo ${n} (${v} %)`, tecuesta:"Te cuesta", cheque:"Te lo devuelven en un cheque: en el surtidor pagas el precio completo.",
        condesc:p=>`Con descuento: ${p} €/L`, condescE:(p,a)=>`Echando ${a}: ${p} €/L`, incluye:"Con tus descuentos.", buscar:"Buscar gasolinera por nombre o calle", todas:n=>`Ver las ${n}`, menos:"Ver menos", nada:"Ninguna coincide.", nolista:"No se ha podido cargar la lista", foot:p=>`Precios oficiales de ${p} del Ministerio para la Transición Ecológica. El servidor los consulta cada 30 minutos; el botón Actualizar solo vuelve a leer el último dato guardado.` },
  gl: { months:["xan","feb","mar","abr","mai","xuñ","xul","ago","set","out","nov","dec"], official:"Dato oficial", nodate:"Sen data", refresh:"Actualizar",
        cheapest:"Máis barata", bestOf:n=>`O mellor prezo das ${n}`, perL:"por litro", fill:"Encher", liters:"litros",
        save:(l,a,n)=>`Con ${l} L aforras ${a} indo a ${n}.`, same:"O mesmo prezo en todas.", byZone:"As máis baratas por concello", mine:"TÚA",
        count:(t,z,m)=>`${t} gasolineiras en ${z} · media ${m}`, alert:z=>`Máis barata en ${z}:`, alertTail:(a,lejos)=>`(${a} menos por litro ${lejos ? "ca mellor das túas nesa zona" : "ca túa mellor opción"}).`,
        ok:"Ningunha máis barata preto.", okTail:"As túas gasolineiras teñen o mellor prezo da zona.", okMin:"As máis baratas de cada concello.",
        cambio:q=>`Cambiou ${q}`, hoy:h=>`hoxe, ${h}`, ayer:"onte", dias:n=>`hai ${n} días`, alMenos:f=>`Sen cambios desde polo menos o ${f}`,
        viejo:n=>`${n} días sen cambiar de prezo`, viejoMin:n=>`Polo menos ${n} días sen cambiar de prezo`, sinDato:f=>`Sen dato novo desde o ${f}`,
        evo:"Evolución", evoDe:g=>`Evolución do prezo en ${g}`, rangos:["7 días","30 días","1 ano","Todo"], cerrar:"Pechar", mapa:"Ver no mapa",
        minmax:(a,b)=>`Mínimo ${a} · máximo ${b}`, inicio:f=>`Historial gardado desde o ${f}.`, fecha:"Detectado", precio:"Prezo", dif:"Diferenza", primero:"primeiro dato",
        nohist:"Non se puido cargar o historial", editar:"Editar esta páxina", nueva:"Fai a túa", widget:"Widget", nodata:"Aínda non hai datos",
        desc:"Desconto", tipos:{c:"Céntimos/litro",p:"%",e:"Saldo en €"}, campos:{c:"Céntimos menos por litro",p:"Porcentaxe de desconto",e:"Saldo que tes (€)"}, echar:"Vou botar", surtidor:"Surtidor", pagas:"Pagas", ahorras:"Aforras", tesale:"Sáeche a", quitar:"Quitar desconto", local:"O desconto gárdase só neste dispositivo.", conclub:(n,v,p,si)=>si ? `Con ${n}: ${p} €/L` : `Se tes ${n} (${v} %): ${p} €/L`, tengo:(n,v)=>`Teño ${n} (${v} %)`, tecuesta:"Cústache", cheque:"Devólvencho nun cheque: no surtidor pagas o prezo completo.",
        condesc:p=>`Con desconto: ${p} €/L`, condescE:(p,a)=>`Botando ${a}: ${p} €/L`, incluye:"Cos teus descontos.", buscar:"Buscar gasolineira por nome ou rúa", todas:n=>`Ver as ${n}`, menos:"Ver menos", nada:"Ningunha coincide.", nolista:"Non se puido cargar a lista", foot:p=>`Prezos oficiais de ${p} do Ministerio para a Transición Ecolóxica. O servidor consúltaos cada 30 minutos; o botón Actualizar só volve ler o último dato gardado.` },
};
const PNAME = { es: { "Gasolina 95 E5":"Gasolina 95 E5", "Gasóleo A habitual":"gasóleo A" }, gl: { "Gasolina 95 E5":"gasolina 95 E5", "Gasóleo A habitual":"gasóleo A" } };
let L = T[document.documentElement.lang] || T.es;
const num = s => typeof s === "number" ? s : parseFloat(String(s || "").replace(",", "."));
const p3 = v => v.toFixed(3).replace(".", ",");
const eur = (v, d = 3) => v.toFixed(d).replace(".", ",") + " €";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const title = s => String(s || "").toLowerCase().replace(/(^|[\s,.(/-])(\p{L})/gu, (m, a, b) => a + b.toUpperCase());
const fechaTxt = f => { const m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})\s+(\d{1,2}):(\d{2})/.exec(f || ""); if (!m) return L.nodate;
  return `${L.official}: ${+m[1]} ${L.months[+m[2] - 1]}, ${m[4].padStart(2, "0")}:${m[5]}`; };
let zonaSel = null, data = null;

const DIA = 86400000, DIAS_VIEJO = 7;   // a partir de 7 días sin cambios se avisa en ámbar
const hora = d => `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
const diaMes = d => `${d.getDate()} ${L.months[d.getMonth()]}` + (d.getFullYear() !== new Date().getFullYear() ? ` ${d.getFullYear()}` : "");
const medianoche = d => new Date(d.getFullYear(), d.getMonth(), d.getDate());

// Línea de "último cambio" de una gasolinera.
function cambioHtml(f) {
  const visto = f.visto ? new Date(f.visto + "Z") : null;   // el servidor escribe en UTC
  if (visto && Date.now() - visto > DIA / 4) return `<span class="cambio viejo">${esc(L.sinDato(diaMes(visto)))}</span>`;
  if (!f.cambio) return `<span class="cambio"></span>`;
  const d = new Date(f.cambio * 1000), pasados = Math.floor((Date.now() - d) / DIA);
  if (pasados >= DIAS_VIEJO) return `<span class="cambio viejo">${esc((f.cambio_exacto ? L.viejo : L.viejoMin)(pasados))}</span>`;
  if (!f.cambio_exacto) return `<span class="cambio">${esc(L.alMenos(diaMes(d)))}</span>`;
  const n = Math.round((medianoche(new Date()) - medianoche(d)) / DIA);
  return `<span class="cambio">${esc(L.cambio(n <= 0 ? L.hoy(hora(d)) : n === 1 ? L.ayer : L.dias(n)))}</span>`;
}
const ICONO = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17h5v-6h6v4h7V7"/></svg>`;
const evoBtn = (f, nombre, texto) => `<button class="evo" data-id="${esc(f.id)}" data-n="${esc(nombre)}" data-d="${esc(title(f.direccion))}" data-m="${esc(f.url || f.mapa)}" aria-label="${esc(L.evoDe(nombre))}">${ICONO}${texto ? esc(L.evo) : ""}</button>`;

function render() {
  const j = data, out = document.getElementById("out");
  L = T[j.idioma] || T.es; document.documentElement.lang = j.idioma || "es";
  const ttl = j.titulo || "Gasolina 95";
  document.getElementById("ttl").textContent = ttl; document.title = ttl;
  const ico = /gas[oó]leo|di[eé]sel/i.test(j.producto || "") ? "/icono-v2.png" : "/icono-v2.png";
  document.getElementById("ico").href = ico; document.getElementById("fav").href = ico;
  document.getElementById("apptitle").content = ttl;
  document.getElementById("rlabel").textContent = L.refresh;
  document.getElementById("foot").innerHTML = esc(L.foot((PNAME[j.idioma] || PNAME.es)[j.producto] || j.producto || "Gasolina 95 E5")) +
    `<nav>${j.perfil ? `<button data-e="">${esc(L.editar)}</button>` : ""}<button data-e="1">${esc(L.nueva)}</button><a href="https://github.com/vps-didac/gasolina/blob/main/WIDGET.md">${esc(L.widget)}</a></nav>`;
  document.querySelectorAll("#foot [data-e]").forEach(b => b.onclick = () => editor(!!b.dataset.e));
  document.getElementById("fecha").textContent = fechaTxt(j.fecha);
  const rows = Object.values(j.estaciones || {}).map(e => ({ ...e, name: e.nombre || title(e.rotulo), url: e.url || e.mapa, p: num(e.precio) }))
    .filter(e => e.p > 0).sort((a, b) => a.p - b.p);
  if (!rows.length) throw new Error("—");
  const low = rows[0].p, high = rows[rows.length - 1].p, spread = high - low;
  let h = "";

  const avisos = j.avisos || [];
  if (avisos.length) for (const a of avisos)
    h += `<a class="alert" href="${esc(a.mapa)}"><span>⚠️</span><span><b>${esc(L.alert(a.zona))}</b> ${esc(title(a.rotulo))}, ${esc(title(a.direccion))}, a <b class="num">${eur(num(a.precio))}</b> ${esc(L.alertTail(eur(num(a.ahorro)), j.lejos))}${cambioHtml(a)}</span></a>`;
  else if (j.modo === "minimos")
    h += `<div class="alert ok"><span>✅</span><span><b>${esc(L.okMin)}</b></span></div>`;
  else
    h += `<div class="alert ok"><span>✅</span><span><b>${esc(L.ok)}</b> ${esc(L.okTail)}</span></div>`;

  h += `<div class="grid">`;
  rows.forEach((e, i) => {
    const d = e.p - low, share = spread > 0 ? d / spread : 0;
    h += `<div class="card ${i === 0 ? "best" : ""}"><a class="go" href="${esc(e.url)}">
      <div>${i === 0 ? `<span class="tag">${esc(L.cheapest)}</span>` : `<span class="tag ghost">·</span>`}<div class="name" style="margin-top:8px">${esc(e.name)}</div><div class="addr">${esc(title(e.direccion))}</div></div>
      <div class="led num">${p3(e.p)}<small>€/L</small></div>
      <div class="diff ${i === 0 ? "" : "gray"} num">${i === 0 ? (rows.length > 1 ? esc(L.bestOf(rows.length)) : "") : "+" + eur(d) + " " + L.perL}</div>
      <div class="bar" aria-hidden="true"><i style="width:${i === 0 ? 0 : Math.max(6, share * 100)}%"></i></div>
    </a>${descHtml(e, e.p)}<div class="pie">${cambioHtml(e)}<span class="botones">${descBtn(e, e.name, e.p)}${evoBtn(e, e.name, true)}</span></div></div>`;
  });
  h += `</div>`;

  const llenar = rows.map(e => ({ ...e, desc: descuento(e.id, e.rotulo), coste: e.p * TANK - rebaja(descuento(e.id, e.rotulo), e.p, TANK) })).sort((x, y) => x.coste - y.coste);
  const ahorro = llenar[llenar.length - 1].coste - llenar[0].coste;
  h += `<h2>${esc(L.fill)} ${TANK} ${esc(L.liters)}</h2><div class="tank">`;
  llenar.forEach((e, i) => h += `<div><span class="${i ? "" : "first"}">${esc(e.name)}${e.desc ? `<span class="mine">${esc(e.desc.club ? "Club" : L.desc)}</span>` : ""}</span><span class="num ${i ? "" : "first"}">${eur(e.coste, 2)}</span></div>`);
  h += `</div><div class="meta">${llenar.some(e => e.desc) ? esc(L.incluye) + " " : ""}${j.lejos || rows.length < 2 ? "" : ahorro >= 0.005 ? esc(L.save(TANK, eur(ahorro, 2), llenar[0].name)) : esc(L.same)}</div>`;

  const zonas = j.zonas || {};
  if (Object.keys(zonas).length) {
    if (!zonas[zonaSel]) zonaSel = Object.keys(zonas)[0];
    h += `<h2>${esc(L.byZone)}</h2><input class="buscar" id="buscar" type="search" autocomplete="off" placeholder="${esc(L.buscar)}" aria-label="${esc(L.buscar)}" value="${esc(busqueda)}"><div class="tabs">`;
    for (const [k, z] of Object.entries(zonas)) h += `<button class="tab ${k === zonaSel ? "on" : ""}" data-z="${k}">${esc(z.nombre)}</button>`;
    const z = zonas[zonaSel];
    h += `</div><div class="list" id="lista"></div><button class="btn mas" id="mas" hidden></button><div class="meta num">${esc(L.count(z.total, z.nombre, eur(num(z.media))))}</div>`;
  }
  out.innerHTML = h;
  out.querySelectorAll(".tab").forEach(b => b.onclick = () => { zonaSel = b.dataset.z; busqueda = ""; render(); });
  conectar(out);
  const buscar = document.getElementById("buscar");
  if (buscar) {
    buscar.oninput = () => { busqueda = buscar.value; pintarLista(); };
    document.getElementById("mas").onclick = () => { verTodas = !verTodas; pintarLista(); };
    pintarLista();
  }
}

// El editor de perfiles se usa poco: se descarga al abrirlo.
function editor(nueva) {
  if (window.abrirEditor) return abrirEditor(nueva);
  const s = document.createElement("script");
  s.src = "/editor.js" + VERSION;
  s.onload = () => abrirEditor(nueva);
  document.head.append(s);
}

// ---- Descuentos -----------------------------------------------------------
// Son de cada persona: se guardan en este navegador y nunca salen de él.
const lee = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const guarda = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch {} };
const clave = id => `desc:${data.carburante}:${id}`;
// Los de CLUBES salen siempre en su marca: en ámbar como aviso, y en verde y contando si lo tienes.
// Tenerlo se dice en el perfil o en la calculadora; lo que escriba cada uno en una gasolinera manda.
const clubDe = rotulo => CLUBES.find(c => c.marca.test(rotulo));
const loTengo = c => lee("club:" + c.id) ?? (data.clubes || []).includes(c.id);
const propio = id => { const d = lee(clave(id)); return d && d.v > 0 && "cpe".includes(d.t) ? d : null; };
const deClub = rotulo => { const c = clubDe(rotulo); return c && loTengo(c) ? { t: "p", v: c.pct, club: true } : null; };
const descuento = (id, rotulo) => propio(id) || deClub(rotulo);
const importe = () => lee("echar") || 20;   // euros marcados en el surtidor

// Cuánto se ahorra al echar `litros` a `precio` €/L.
function rebaja(d, precio, litros) {
  if (!d) return 0;
  const total = precio * litros;
  return Math.min(total, d.t === "c" ? d.v / 100 * litros : d.t === "p" ? total * d.v / 100 : d.v);
}
function descHtml(f, precio) {
  const d = descuento(f.id, f.rotulo), c = clubDe(f.rotulo);
  if (c && (!d || d.club))
    return `<span class="condesc num ${d ? "" : "aviso"}">${esc(L.conclub(c.nombre, c.pct, p3(precio * (1 - c.pct / 100)), !!d))}</span>`;
  if (!d) return "";
  const euros = importe(), litros = euros / precio, p = p3((euros - rebaja(d, precio, litros)) / litros);
  return `<span class="condesc num">${esc(d.t === "e" ? L.condescE(p, eur(euros, 0)) : L.condesc(p))}</span>`;
}
const PCT = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/></svg>`;
const descBtn = (f, nombre, precio, texto) => `<button class="evo calc ${descuento(f.id, f.rotulo) ? "on" : ""}" data-id="${esc(f.id)}" data-r="${esc(f.rotulo)}" data-n="${esc(nombre)}" data-d="${esc(title(f.direccion))}" data-p="${precio}" aria-label="${esc(L.desc + ": " + nombre)}">${PCT}${texto ? esc(L.desc) : ""}</button>`;

function abrirDescuento({ id, n, d, p, r }) {
  const dlg = document.getElementById("calc"), precio = +p;
  const c = clubDe(r), mio = propio(id);
  let desc = descuento(id, r), tipo = mio ? mio.t : "c";
  dlg.innerHTML = `<header><div><h2>${esc(n)}</h2><div class="sub gray">${esc(d)} · <span class="num">${eur(precio)}</span></div></div><button class="btn" data-x>${esc(L.cerrar)}</button></header>
    ${c ? `<label class="club"><input type="checkbox" ${loTengo(c) ? "checked" : ""}><span><b>${esc(L.tengo(c.nombre, c.pct))}</b><small>${esc(L.cheque)}</small></span></label>` : ""}
    <div class="tabs">${Object.entries(L.tipos).map(([k, t]) => `<button class="tab" data-t="${k}">${esc(t)}</button>`).join("")}</div>
    <label class="campo"><span></span><input type="text" inputmode="decimal" autocomplete="off" value="${mio ? String(mio.v).replace(".", ",") : ""}"></label>
    <label class="campo"><span>${esc(L.echar)} <b class="num" data-euros></b></span><input type="range" min="5" max="120" step="1" value="${importe()}"></label>
    <dl class="res num"></dl>
    <button class="btn" data-q>${esc(L.quitar)}</button><p class="meta">${esc(L.local)}</p>`;
  const [campo, barra] = dlg.querySelectorAll(".campo input"), socio = dlg.querySelector(".club input");
  const pintar = () => {
    dlg.querySelectorAll("[data-t]").forEach(b => { b.classList.toggle("on", b.dataset.t === tipo); b.setAttribute("aria-pressed", b.dataset.t === tipo); });
    campo.previousElementSibling.textContent = L.campos[tipo];
    const euros = +barra.value, litros = euros / precio, ahorro = rebaja(desc, precio, litros);
    dlg.querySelector("[data-euros]").textContent = `${eur(euros, 0)} (${litros.toFixed(1).replace(".", ",")} L)`;
    dlg.querySelector(".res").innerHTML = `<div><dt>${esc(desc?.club ? L.tecuesta : L.pagas)}</dt><dd>${eur(euros - ahorro, 2)}</dd></div><div><dt>${esc(L.ahorras)}</dt><dd>${eur(ahorro, 2)}</dd></div><div class="final"><dt>${esc(L.tesale)}</dt><dd>${p3((euros - ahorro) / litros)} €/L</dd></div>`;
    dlg.querySelector("[data-q]").hidden = !desc || !!desc.club;
  };
  const cambiar = () => {
    const v = num(campo.value), max = { c: 100, p: 100, e: 1000 }[tipo];
    guarda(clave(id), v > 0 && v <= max ? { t: tipo, v } : null);
    desc = descuento(id, r);
    pintar();
  };
  if (socio) socio.onchange = () => { guarda("club:" + c.id, socio.checked); desc = descuento(id, r); pintar(); };
  campo.oninput = cambiar;
  barra.oninput = () => { guarda("echar", +barra.value); pintar(); };
  dlg.querySelectorAll("[data-t]").forEach(b => b.onclick = () => { if (b.dataset.t !== tipo) { tipo = b.dataset.t; campo.value = ""; cambiar(); } });
  dlg.querySelector("[data-q]").onclick = () => { campo.value = ""; cambiar(); };
  dlg.querySelector("[data-x]").onclick = () => dlg.close();
  dlg.onclick = e => { if (e.target === dlg) dlg.close(); };
  dlg.onclose = render;
  pintar();
  dlg.showModal();
}

// ---- Buscar entre todas las gasolineras de tus municipios -----------------
let todas = null, busqueda = "", verTodas = false;
const plano = s => String(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

async function cargarTodas() {
  if (!todas) {
    const r = await fetch("todas.json?t=" + Date.now(), { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    todas = await r.json();
  }
  return todas;
}

function filaHtml(f, i, mias) {
  const precio = num(f.precio), nombre = title(f.rotulo);
  return `<div class="fila"><a class="item ${i === 0 ? "cheap" : ""}" href="${esc(f.mapa)}"><span class="rank">${i + 1}</span>
    <span><b>${esc(nombre)}</b>${mias ? `<span class="mine">${esc(L.mine)}</span>` : ""}<div class="dim" style="font-size:13px">${esc(title(f.direccion))}</div>${cambioHtml(f)}${descHtml(f, precio)}</span>
    <span class="p num">${p3(precio)}</span></a><span class="botones">${descBtn(f, nombre, precio)}${evoBtn(f, nombre, false)}</span></div>`;
}

// Pinta la lista de la zona sin redibujar la página, para no quitar el foco al buscador.
async function pintarLista() {
  const el = document.getElementById("lista"), mas = document.getElementById("mas");
  if (!el) return;
  const z = data.zonas[zonaSel], q = plano(busqueda.trim());
  let filas = z.top, aviso = "";
  if (q || verTodas) {
    try {
      const t = await cargarTodas();
      // Al buscar se mira en todos tus municipios, no solo en la pestaña abierta.
      filas = q ? Object.values(t).flat().filter(f => plano(`${f.rotulo} ${f.direccion}`).includes(q)).sort((a, b) => a.precio - b.precio).slice(0, 30)
                : t[zonaSel] || z.top;
    } catch (e) { aviso = `${L.nolista} (${e.message}).`; }
    if (q !== plano(busqueda.trim()) || !el.isConnected) return;   // se ha seguido escribiendo
  }
  const mias = new Set(data.modo === "minimos" ? [] : Object.values(data.estaciones).map(e => e.id));
  el.innerHTML = filas.map((f, i) => filaHtml(f, i, mias.has(f.id))).join("") || `<div class="item dim">${esc(L.nada)}</div>`;
  if (aviso) el.insertAdjacentHTML("beforeend", `<div class="item err">${esc(aviso)}</div>`);
  mas.textContent = verTodas ? L.menos : L.todas(z.total);
  mas.hidden = !!q || z.total <= z.top.length;
  conectar(el);
}

function conectar(el) {
  el.querySelectorAll(".evo:not(.calc)").forEach(b => b.onclick = () => abrirEvolucion(b.dataset));
  el.querySelectorAll(".calc").forEach(b => b.onclick = () => abrirDescuento(b.dataset));
}

// ---- Ventana de evolución -------------------------------------------------
const RANGOS = [7, 30, 365, Infinity];
let rangoSel = 1;

async function abrirEvolucion({ id, n, d, m }) {
  const dlg = document.getElementById("evo");
  dlg.innerHTML = `<header><div><h2>${esc(n)}</h2><div class="sub gray">${esc(d)}</div></div><button class="btn" data-x>${esc(L.cerrar)}</button></header>
    <div class="tabs">${L.rangos.map((t, i) => `<button class="tab" data-r="${i}">${esc(t)}</button>`).join("")}</div>
    <div class="cuerpo"></div>${m ? `<p class="meta"><a href="${esc(m)}" style="text-decoration:underline">${esc(L.mapa)}</a></p>` : ""}`;
  dlg.querySelector("[data-x]").onclick = () => dlg.close();
  dlg.onclick = e => { if (e.target === dlg) dlg.close(); };
  dlg.showModal();
  const cuerpo = dlg.querySelector(".cuerpo");
  let cambios;
  try {
    const r = await fetch(`/historial/${data.carburante}/${id}.json`, { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    cambios = (await r.json()).map(([t, p]) => ({ t: t * 1000, p: p / 1000 }));
    if (!cambios.length) throw new Error("0");
  } catch (e) {
    cuerpo.innerHTML = `<div class="err">${esc(L.nohist)} (${esc(e.message)}).</div>`; return;
  }
  const pintar = () => {
    dlg.querySelectorAll("[data-r]").forEach((b, i) => { b.classList.toggle("on", i === rangoSel); b.setAttribute("aria-pressed", i === rangoSel); });
    pintarEvolucion(cuerpo, cambios, RANGOS[rangoSel]);
  };
  dlg.querySelectorAll("[data-r]").forEach(b => b.onclick = () => { rangoSel = +b.dataset.r; pintar(); });
  pintar();
}

function pintarEvolucion(el, cambios, dias) {
  const fin = Date.now(), ini = Math.max(cambios[0].t, fin - dias * DIA);
  const previo = cambios.filter(c => c.t <= ini).pop();                    // precio que ya había al empezar el rango
  const pts = [{ t: ini, p: previo.p }, ...cambios.filter(c => c.t > ini)];
  const min = Math.min(...pts.map(c => c.p)), max = Math.max(...pts.map(c => c.p));
  const lista = cambios.map((c, i) => ({ ...c, dif: i ? c.p - cambios[i - 1].p : null })).filter(c => c.t >= ini).reverse();
  el.innerHTML = `<div class="graf"></div><div class="meta num">${esc(L.minmax(eur(min), eur(max)))}. ${esc(L.inicio(diaMes(new Date(cambios[0].t))))}</div>` +
    (lista.length ? `<table class="cambios num"><thead><tr><th>${esc(L.fecha)}</th><th>${esc(L.precio)}</th><th>${esc(L.dif)}</th></tr></thead><tbody>${lista.slice(0, 30).map(c =>
      `<tr><td>${esc(diaMes(new Date(c.t)))}, ${hora(new Date(c.t))}</td><td>${eur(c.p)}</td><td class="gray">${c.dif === null ? esc(L.primero) : (c.dif > 0 ? "▲ +" : "▼ −") + eur(Math.abs(c.dif))}</td></tr>`).join("")}</tbody></table>` : "");

  const g = el.querySelector(".graf"), W = g.clientWidth, H = 220, izq = 46, der = 10, arr = 26, aba = 24;
  const paso = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5].find(s => (max - min) / s <= 3) || 1;
  let y0 = Math.floor(min / paso + 1e-6) * paso, y1 = Math.ceil(max / paso - 1e-6) * paso;
  if (y1 - y0 < paso * 1.5) { y0 -= paso; y1 += paso; }
  const x = t => izq + (t - ini) / Math.max(fin - ini, 1) * (W - izq - der), y = p => arr + (y1 - p) / (y1 - y0) * (H - arr - aba);
  let s = "";
  for (let v = y0; v <= y1 + 1e-6; v += paso)
    s += `<line x1="${izq}" x2="${W - der}" y1="${y(v)}" y2="${y(v)}" stroke="#ECEEF11F"/><text x="${izq - 8}" y="${y(v) + 4}" text-anchor="end">${p3(v)}</text>`;
  const corto = fin - ini < 2 * DIA, fmt = t => corto ? hora(new Date(t)) : diaMes(new Date(t));
  s += `<text x="${izq}" y="${H - 6}">${fmt(ini)}</text><text x="${W - der}" y="${H - 6}" text-anchor="end">${corto ? hora(new Date(fin)) : L.hoy("").replace(/, $/, "")}</text>`;
  if (fin - ini > 4 * DIA) s += `<text x="${(izq + W - der) / 2}" y="${H - 6}" text-anchor="middle">${fmt((ini + fin) / 2)}</text>`;
  // Escalones: el precio se mantiene hasta el siguiente cambio.
  let d = `M${x(ini)} ${y(pts[0].p)}`;
  for (const c of pts.slice(1)) d += `H${x(c.t)}V${y(c.p)}`;
  d += `H${x(fin)}`;
  s += `<path d="${d}" fill="none" stroke="var(--amber)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
    <g class="cur" visibility="hidden"><line y1="${arr}" y2="${H - aba}" stroke="#ECEEF166"/><circle r="5" fill="var(--amber)" stroke="var(--card)" stroke-width="2"/></g>`;
  g.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(L.minmax(eur(min), eur(max)))}">${s}</svg><div class="tip num" hidden></div>`;
  const cur = g.querySelector(".cur"), tip = g.querySelector(".tip");
  g.onpointermove = g.onpointerdown = e => {
    const px = Math.min(Math.max(e.clientX - g.getBoundingClientRect().left, izq), W - der);
    const t = ini + (px - izq) / (W - izq - der) * (fin - ini), c = pts.filter(q => q.t <= t).pop() || pts[0];
    cur.setAttribute("visibility", "visible");
    cur.firstElementChild.setAttribute("x1", px); cur.firstElementChild.setAttribute("x2", px);
    cur.lastElementChild.setAttribute("cx", px); cur.lastElementChild.setAttribute("cy", y(c.p));
    tip.hidden = false; tip.innerHTML = `<b>${eur(c.p)}</b> <span class="gray">${diaMes(new Date(t))}${corto ? ", " + hora(new Date(t)) : ""}</span>`;
    tip.style.left = Math.min(Math.max(px - tip.offsetWidth / 2, 0), W - tip.offsetWidth) + "px";
  };
  g.onpointerleave = () => { cur.setAttribute("visibility", "hidden"); tip.hidden = true; };
}

async function load() {
  const btn = document.getElementById("again");
  btn.classList.remove("spin"); void btn.offsetWidth; btn.classList.add("spin");
  try {
    const r = await fetch("gasolina.json?t=" + Date.now(), { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    data = await r.json();
    todas = null;
    render();
  } catch (e) {
    document.getElementById("out").innerHTML = `<div class="err">${esc(L.nodata)} (${esc(e.message)}).</div>`;
  }
}
document.getElementById("again").onclick = load;
load();
