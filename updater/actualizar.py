#!/usr/bin/env python3
# Precios oficiales del Ministerio -> base de datos (toda Espana) -> un JSON por perfil en $DATOS/public
#   /            -> perfil principal (gasolina.json)
#   /abu/        -> perfil "abu"     (abu/gasolina.json)
# Para un amigo nuevo: copia un bloque de PERFILES, cambia "ruta" y crea su
# pagina en web/public/<ruta>/index.html (los tests avisan si falta).
import json, unicodedata, urllib.request, datetime, os, time

import bd

DATOS = os.environ.get("DATOS", "/datos")   # volumen: fuera de la imagen y del repositorio
BASE = os.path.join(DATOS, "public")
HOSTS = ["https://sedeaplicaciones.minetur.gob.es", "https://energia.serviciosmin.gob.es"]
API = "/ServiciosRESTCarburantes/PreciosCarburantes"
PROVINCIA = 15   # A Coruna: la de los concellos de abajo

# Concellos: clave -> (nombre a mostrar, nombre del Ministerio en mayusculas y sin tildes)
CONCELLOS = {
    "teo": ("Teo", "TEO"),
    "santiago": ("Santiago", "SANTIAGO DE COMPOSTELA"),
    "coruna": ("A Coruña", "CORUNA (A)"),
    "arteixo": ("Arteixo", "ARTEIXO"),
}

PERFILES = [
    {   # Perfil principal: 3 gasolineras fijas, Gasolina 95, castellano
        "ruta": "", "idioma": "es", "producto": "Gasolina 95 E5", "titulo": "Gasolina 95",
        "estaciones": [
            {"clave": "gvoil", "id": "249", "nombre": "Gvoil Teo", "url": "https://maps.app.goo.gl/8isYyeWALEWarYYcA"},
            {"clave": "plenergy", "id": "15064", "nombre": "Plenergy Santiago", "url": "https://maps.app.goo.gl/sezJ2yPw4N9DZVWt8"},
            {"clave": "carbugal", "id": "645", "nombre": "Carbugal Coliseum", "url": "https://maps.app.goo.gl/xWD2spJH1hCxudsh8"},
        ],
        "zonas": ["teo", "santiago", "coruna"],
    },
    {   # Abu: la mas barata de cada concello, Gasoleo A, gallego
        "ruta": "abu", "idioma": "gl", "producto": "Gasóleo A habitual", "titulo": "Gasóleo",
        "estaciones": [{"clave": "coruna", "min": "coruna"}, {"clave": "arteixo", "min": "arteixo"}, {"clave": "santiago", "min": "santiago"}],
        "zonas": ["coruna", "arteixo", "santiago"],
    },
]
AVISO = 0.005   # aviso si en una zona hay una al menos medio centimo mas barata que la mejor de las 3
TOP = 5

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
            "visto": iso(r["visto"]), "cambio": r["desde"], "cambio_exacto": bool(r["exacto"])}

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

# 1. Descargar toda Espana y guardarla. Una lista a medias tambien sirve: actualiza lo que trae.
fechas = {}   # carburante -> fecha del Ministerio, solo si ha venido nuestra provincia
for producto in dict.fromkeys(P["producto"] for P in PERFILES):
    pid = ids.get(n(producto))
    if not pid:
        print(now, "producto no encontrado:", producto); continue
    lista = []
    for ruta in (f"FiltroProducto/{pid}", f"FiltroProvinciaProducto/{PROVINCIA}/{pid}"):
        d = get("/EstacionesTerrestres/" + ruta)
        if d:
            lista += [leer(e) for e in d["ListaEESSPrecio"] if num(e.get("PrecioProducto"))]
        if any(e["provincia"] == PROVINCIA for e in lista):
            fechas[pid] = d.get("Fecha", ""); break
        # La nacional ha fallado o no trae nuestra provincia: se pide aparte.
    if not lista:
        print(now, producto, "sin datos; todo se queda como estaba"); continue
    cambios, incompletas = bd.guardar(con, pid, lista, ahora)
    print(now, producto, f"{len(lista)} gasolineras, {cambios} precios nuevos" + (f", provincias incompletas: {incompletas}" if incompletas else ""))

# 2. Generar el JSON de cada perfil desde la base de datos.
for P in PERFILES:
    pid = ids.get(n(P["producto"]))
    if pid not in fechas: continue   # sin datos nuevos: se mantiene el ultimo archivo
    carpeta = os.path.join(BASE, P["ruta"])
    dest = os.path.join(carpeta, "gasolina.json")
    try:
        with open(dest) as fh: previo = json.load(fh).get("estaciones", {})
    except Exception:
        previo = {}
    lista = bd.vigentes(con, pid, PROVINCIA)   # ya ordenada por precio
    por_concello = {k: [ficha(r) for r in lista if n(r["municipio"]) == m] for k, (_, m) in CONCELLOS.items()}
    cuentan = {str(r["id"]) for r in lista}   # las que no llevan dias sin aparecer

    out = {"fecha": fechas[pid], "generado": now, "idioma": P["idioma"], "carburante": pid, "titulo": P["titulo"],
           "producto": P["producto"], "modo": "minimos" if any("min" in s for s in P["estaciones"]) else "fijas",
           "estaciones": {}, "zonas": {}, "avisos": []}
    for s in P["estaciones"]:
        if "min" in s:
            z = por_concello.get(s["min"]) or []
            if not z: continue
            f = dict(z[0]); f["nombre"] = f"{f['rotulo'].title()} · {CONCELLOS[s['min']][0]}"; f["url"] = f["mapa"]
        else:
            r = bd.una(con, pid, int(s["id"]))
            f = ficha(r) if r else previo.get(s["clave"])   # previo: solo si aun no esta en la base de datos
            if not f: continue
            f["nombre"], f["url"] = s["nombre"], s["url"]
        if f.get("visto") != now: f["sin_dato_nuevo"] = True   # no venia en esta lista: es su ultimo precio conocido
        out["estaciones"][s["clave"]] = f
        print(P["ruta"] or "/", s["clave"], "->", f["rotulo"], f["direccion"], f["precio"])
    if not out["estaciones"]:
        print(now, P["ruta"] or "/", "ninguna gasolinera encontrada; se mantiene el ultimo archivo"); continue

    mias = {s["id"] for s in out["estaciones"].values()}
    precios = [s["precio"] for s in out["estaciones"].values() if s["id"] in cuentan]
    mejor = min(precios or [s["precio"] for s in out["estaciones"].values()])
    for k in P["zonas"]:
        z = [dict(f, mia=f["id"] in mias) for f in por_concello.get(k) or []]
        if not z: continue
        out["zonas"][k] = {"nombre": CONCELLOS[k][0], "total": len(z), "media": round(sum(f["precio"] for f in z) / len(z), 3), "top": z[:TOP]}
        m = z[0]
        if not m["mia"] and m["precio"] <= mejor - AVISO:
            out["avisos"].append({**m, "zona": CONCELLOS[k][0], "ahorro": round(mejor - m["precio"], 3)})
            print("AVISO", P["ruta"] or "/", CONCELLOS[k][0], m["rotulo"], m["direccion"], m["precio"])

    escribir(dest, out)

    # Un archivo por gasolinera para las graficas; la web solo pide el que se abre.
    for i in mias | {f["id"] for k in P["zonas"] for f in por_concello.get(k) or []}:
        escribir(os.path.join(BASE, "historial", str(pid), i + ".json"), bd.historial(con, pid, int(i)))

con.close()
