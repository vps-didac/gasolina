#!/usr/bin/env python3
# Precios oficiales del Ministerio -> base de datos (toda Espana) -> un JSON por perfil en $DATOS/public
# Cada perfil es un archivo de perfiles/ (ver perfiles/README.md).
import json, unicodedata, urllib.request, datetime, math, os, pathlib, time

import bd, perfiles

DATOS = os.environ.get("DATOS", "/datos")   # volumen: fuera de la imagen y del repositorio
BASE = os.path.join(DATOS, "public")
HOSTS = ["https://sedeaplicaciones.minetur.gob.es", "https://energia.serviciosmin.gob.es"]
API = "/ServiciosRESTCarburantes/PreciosCarburantes"
PERFILES = os.environ.get("PERFILES") or pathlib.Path(__file__).resolve().parent.parent / "perfiles"
AVISO = 0.005   # aviso si en una zona hay una al menos medio centimo mas barata que la mejor de las 3
TOP = 5
CERCA = 100     # km: mas lejos no tiene sentido comparar, nadie va a otra ciudad solo a repostar

n = lambda s: unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().upper()
num = lambda s: float(str(s).replace(",", ".")) if s else None
iso = lambda t: datetime.datetime.fromtimestamp(t).isoformat(timespec="seconds")
ahora = int(time.time())
now = iso(ahora)

def get(path):
    for h in HOSTS:
        try:
            req = urllib.request.Request(h + API + path, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.loads(r.read().decode("utf-8-sig"))
            if d if isinstance(d, list) else d.get("ListaEESSPrecio"):
                print(now, "ok", h, path); return d
            print(now, h, path, "vacio")
        except Exception as e:
            print(now, h, path, "error:", e)
    return None

def leer(e):
    """Gasolinera del Ministerio -> fila para la base de datos."""
    return {"id": int(e["IDEESS"]), "rotulo": e["Rótulo"].strip(), "direccion": e["Dirección"].strip(),
            "municipio": e.get("Municipio", ""), "provincia": int(e["IDProvincia"]), "horario": e.get("Horario", ""),
            "lat": num(e.get("Latitud")), "lon": num(e.get("Longitud (WGS84)")),
            "precio": round(num(e["PrecioProducto"]) * 1000)}

def ficha(r):
    """Fila de la base de datos -> gasolinera del JSON, con el formato de siempre."""
    lat, lon = r["lat"], r["lon"]
    return {"id": str(r["id"]), "rotulo": r["rotulo"], "direccion": r["direccion"],
            "municipio": r["municipio"], "precio": r["precio"] / 1000, "horario": r["horario"],
            "mapa": f"https://www.google.com/maps/search/?api=1&query={lat},{lon}" if lat and lon else "",
            "lat": lat, "lon": lon, "visto": iso(r["visto"]), "cambio": r["desde"], "cambio_exacto": bool(r["exacto"])}

def km(a, b):
    """Distancia en linea recta entre dos gasolineras (0 si falta alguna posicion)."""
    if not all(x.get(c) for x in (a, b) for c in ("lat", "lon")): return 0
    la, lb = math.radians(a["lat"]), math.radians(b["lat"])
    h = math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(math.radians(b["lon"] - a["lon"]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

def escribir(dest, datos):
    """Escribe un JSON de golpe, y solo si ha cambiado."""
    texto = json.dumps(datos, ensure_ascii=False)
    try:
        with open(dest) as fh:
            if fh.read() == texto: return
    except FileNotFoundError:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest + ".tmp", "w") as fh: fh.write(texto)
    os.replace(dest + ".tmp", dest)

con = bd.abrir(DATOS)

# Identificador de cada carburante. Si falla la consulta, valen los de la ultima vez.
productos = get("/Listados/ProductosPetroliferos/") or []
with con:
    con.executemany("INSERT OR REPLACE INTO carburantes VALUES (?, ?)", [(p["NombreProducto"], int(p["IDProducto"])) for p in productos])
ids = {n(r["nombre"]): r["id"] for r in con.execute("SELECT * FROM carburantes")}

lista_perfiles, errores = perfiles.leer_todos(PERFILES)
for archivo, e in errores.items():
    print(now, "perfil con errores, se ignora:", archivo, e)

def situar(P):
    """Busca los municipios del perfil. Devuelve [(nombre del Ministerio, provincia)]."""
    return [perfiles.buscar(m, conocidos) for m in P["municipios"]]

def leer_municipios():
    por_provincia = bd.municipios(con)
    nombres = {}   # con los dos nombres: el del Ministerio y el normal
    for prov, ms in por_provincia.items():
        for m in ms: nombres.setdefault(perfiles.bonito(m), []).append(prov)
    return por_provincia, nombres

por_provincia, conocidos = leer_municipios()
provincias = set()   # las que usa algun perfil
for P in lista_perfiles:
    try: provincias |= {p for _, p in situar(P)}
    except perfiles.Error: pass

# 1. Descargar toda Espana y guardarla. Una lista a medias tambien sirve: actualiza lo que trae.
fechas, vinieron = {}, {}   # por carburante: fecha del Ministerio y provincias que han venido
for producto, _ in perfiles.CARBURANTES.values():
    pid = ids.get(n(producto))
    if not pid:
        print(now, "producto no encontrado:", producto); continue
    lista = []
    d = get(f"/EstacionesTerrestres/FiltroProducto/{pid}")
    if d: lista += [leer(e) for e in d["ListaEESSPrecio"] if num(e.get("PrecioProducto"))]
    # La nacional ha fallado o no trae alguna de nuestras provincias: se piden aparte.
    for prov in sorted(provincias - {e["provincia"] for e in lista}):
        dp = get(f"/EstacionesTerrestres/FiltroProvinciaProducto/{prov:02d}/{pid}")
        if not dp: break   # el Ministerio esta caido: no insistir
        d = dp
        lista += [leer(e) for e in dp["ListaEESSPrecio"] if num(e.get("PrecioProducto"))]
    if not lista:
        print(now, producto, "sin datos; todo se queda como estaba"); continue
    fechas[pid], vinieron[pid] = d.get("Fecha", ""), {e["provincia"] for e in lista}
    cambios, incompletas = bd.guardar(con, pid, lista, ahora)
    print(now, producto, f"{len(lista)} gasolineras, {cambios} precios nuevos" + (f", provincias incompletas: {incompletas}" if incompletas else ""))

# Listas para hacerse un perfil: municipios y numero de cada gasolinera.
por_provincia, conocidos = leer_municipios()
if fechas:
    escribir(os.path.join(BASE, "municipios.json"), dict(sorted(conocidos.items())))
    for prov, ms in por_provincia.items():
        escribir(os.path.join(BASE, "gasolineras", f"{prov}.json"), {perfiles.bonito(m): g for m, g in ms.items()})

# 2. Generar el JSON de cada perfil desde la base de datos.
def generar(P):
    pid = ids.get(n(P["producto"]))
    zonas = {perfiles.slug(m): (perfiles.CORTOS.get(m, m), m, prov) for m, prov in situar(P)}
    if not vinieron.get(pid, set()) & {z[2] for z in zonas.values()}: return   # sin datos nuevos: se mantiene el ultimo archivo
    carpeta = os.path.join(BASE, P["ruta"])
    dest = os.path.join(carpeta, "gasolina.json")
    try:
        with open(dest) as fh: previo = json.load(fh).get("estaciones", {})
    except Exception:
        previo = {}
    por_zona = {k: [ficha(r) for r in bd.vigentes(con, pid, prov) if perfiles.bonito(r["municipio"]) == m] for k, (_, m, prov) in zonas.items()}
    fijas = {}   # clave -> gasolinera
    for g in P["gasolineras"]:
        r = bd.una(con, pid, g["id"])
        f = ficha(r) if r else previo.get(g["clave"])   # previo: solo si aun no esta en la base de datos
        if not f:
            print(P["ruta"] or "/", g["id"], "sin precio de", P["producto"]); continue
        muni = perfiles.bonito(f["municipio"])
        f["nombre"] = g.get("nombre") or f"{f['rotulo'].title()} · {perfiles.CORTOS.get(muni, muni)}"
        f["url"] = g.get("mapa") or f["mapa"]
        fijas[g["clave"]] = f
    for k, z in por_zona.items() if not P["gasolineras"] else []:   # sin fijas: la mas barata de cada municipio
        if z: fijas[k] = {**z[0], "nombre": f"{z[0]['rotulo'].title()} · {zonas[k][0]}", "url": z[0]["mapa"]}
    if not fijas:
        print(now, P["ruta"] or "/", "ninguna gasolinera encontrada; se mantiene el ultimo archivo"); return

    out = {"fecha": fechas[pid], "generado": now, "idioma": P["idioma"], "carburante": pid, "titulo": P["titulo"],
           "producto": P["producto"], "modo": "fijas" if P["gasolineras"] else "minimos",
           "estaciones": {}, "zonas": {}, "avisos": []}
    for clave, f in fijas.items():
        if f.get("visto") != now: f["sin_dato_nuevo"] = True   # no venia en esta lista: es su ultimo precio conocido
        out["estaciones"][clave] = f
        print(P["ruta"] or "/", clave, "->", f["rotulo"], f["direccion"], f["precio"])
    # El perfil tal como esta escrito, para el editor de la web.
    out["perfil"] = {"nombre": P["nombre"], "idioma": P["idioma"], "carburante": P["carburante"], "municipios": P["municipios"],
                     "gasolineras": P["escritas"], "clubes": P["clubes"]}
    if P["clubes"]: out["clubes"] = P["clubes"]
    out["lejos"] = any(km(a, b) > CERCA for a in fijas.values() for b in fijas.values())   # la web no propone ir de una a otra

    mias = {f["id"] for f in fijas.values()}
    caduca = iso(ahora - bd.DIAS_SIN_DATO * 86400)
    for k, z in por_zona.items():
        if not z: continue
        z = [dict(f, mia=f["id"] in mias) for f in z]
        out["zonas"][k] = {"nombre": zonas[k][0], "total": len(z), "media": round(sum(f["precio"] for f in z) / len(z), 3), "top": z[:TOP]}
        m = z[0]
        cerca = [f for f in fijas.values() if km(f, m) <= CERCA]   # se compara solo con las tuyas que quedan a mano
        cerca = [f["precio"] for f in cerca if f.get("visto", "") >= caduca] or [f["precio"] for f in cerca]
        if not m["mia"] and cerca and m["precio"] <= min(cerca) - AVISO:
            out["avisos"].append({**m, "zona": zonas[k][0], "ahorro": round(min(cerca) - m["precio"], 3)})
            print("AVISO", P["ruta"] or "/", zonas[k][0], m["rotulo"], m["direccion"], m["precio"])

    escribir(dest, out)
    # Todas las de sus municipios, para el buscador; la web solo lo pide al usarlo.
    escribir(os.path.join(carpeta, "todas.json"), {k: z for k, z in por_zona.items() if z})

    # Un archivo por gasolinera para las graficas; la web solo pide el que se abre.
    for i in mias | {f["id"] for z in por_zona.values() for f in z}:
        escribir(os.path.join(BASE, "historial", str(pid), i + ".json"), bd.historial(con, pid, int(i)))

for P in lista_perfiles:
    try: generar(P)
    except perfiles.Error as e: print(now, "perfil", P["nombre"], "sin actualizar:", e)

# Perfiles borrados: sin su gasolina.json, la pagina deja de existir.
rutas = {P["ruta"] for P in lista_perfiles} | {pathlib.Path(a).stem for a in errores}
for f in pathlib.Path(BASE).glob("*/gasolina.json"):
    if f.parent.name not in rutas:
        f.unlink(); (f.parent / "todas.json").unlink(missing_ok=True); print(now, "perfil retirado:", f.parent.name)

con.close()
