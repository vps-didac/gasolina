#!/usr/bin/env python3
# Precios oficiales del Ministerio -> un JSON por perfil en $DATOS/public
#   /            -> perfil principal (gasolina.json)
#   /abu/        -> perfil "abu"     (abu/gasolina.json)
# Para un amigo nuevo: copia un bloque de PERFILES, cambia "ruta" y crea su
# pagina en web/public/<ruta>/index.html (los tests avisan si falta).
import json, unicodedata, urllib.request, datetime, os, sys

DATOS = os.environ.get("DATOS", "/datos")   # volumen: fuera de la imagen y del repositorio
BASE = os.path.join(DATOS, "public")
HOSTS = ["https://sedeaplicaciones.minetur.gob.es", "https://energia.serviciosmin.gob.es"]
API = "/ServiciosRESTCarburantes/PreciosCarburantes"
PROVINCIA = "15"   # A Coruna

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
MINIMO = 0.9    # una lista con menos del 90 % de las gasolineras habituales se considera incompleta
ESTADO = os.path.join(DATOS, "estado.json")   # fuera de public: no se publica en la web

n = lambda s: unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().upper()
num = lambda s: float(str(s).replace(",", ".")) if s else None
now = datetime.datetime.now().isoformat(timespec="seconds")

def get(path):
    for h in HOSTS:
        try:
            req = urllib.request.Request(h + API + path, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode("utf-8-sig"))
            if d if isinstance(d, list) else d.get("ListaEESSPrecio"):
                print(now, "ok", h, path); return d
            print(now, h, path, "vacio")
        except Exception as e:
            print(now, h, path, "error:", e)
    return None

def ficha(e):
    lat, lon = num(e.get("Latitud")), num(e.get("Longitud (WGS84)"))
    return {"id": str(e["IDEESS"]), "rotulo": e["Rótulo"].strip(), "direccion": e["Dirección"].strip(),
            "municipio": e.get("Municipio", ""), "precio": num(e["PrecioProducto"]), "horario": e.get("Horario", ""),
            "mapa": f"https://www.google.com/maps/search/?api=1&query={lat},{lon}" if lat and lon else ""}

productos = get("/Listados/ProductosPetroliferos/") or []
ids = {n(p["NombreProducto"]): p["IDProducto"] for p in productos}
cache = {}
try:
    with open(ESTADO) as fh: estado = json.load(fh)   # gasolineras que trajo la ultima lista buena, por carburante
except Exception:
    estado = {}
for P in PERFILES:
    pid = ids.get(n(P["producto"]))
    if not pid:
        print(now, P["ruta"] or "/", "producto no encontrado:", P["producto"]); continue
    if pid not in cache:
        d = get(f"/EstacionesTerrestres/FiltroProvinciaProducto/{PROVINCIA}/{pid}")
        cache[pid] = d
    d = cache[pid]
    if not d:
        print(now, P["ruta"] or "/", "sin datos; se mantiene el ultimo archivo"); continue
    lista = [ficha(e) for e in d["ListaEESSPrecio"] if num(e.get("PrecioProducto"))]
    # Lista incompleta: el Ministerio a veces devuelve solo una parte de las gasolineras.
    # Si llegan menos del 90 % de las de la ultima vez buena, no se toca nada.
    ref = estado.get(pid, 0)
    if ref and len(lista) < ref * MINIMO:
        print(now, P["ruta"] or "/", f"lista incompleta ({len(lista)} de ~{ref}); se mantiene el ultimo archivo"); continue
    estado[pid] = len(lista)
    carpeta = os.path.join(BASE, P["ruta"])
    dest = os.path.join(carpeta, "gasolina.json")
    try:
        with open(dest) as fh: previo = json.load(fh).get("estaciones", {})
    except Exception:
        previo = {}
    por_concello = {k: sorted((f for f in lista if n(f["municipio"]) == m), key=lambda f: f["precio"]) for k, (_, m) in CONCELLOS.items()}

    out = {"fecha": d.get("Fecha", ""), "generado": now, "idioma": P["idioma"], "titulo": P["titulo"],
           "producto": P["producto"], "modo": "minimos" if any("min" in s for s in P["estaciones"]) else "fijas",
           "estaciones": {}, "zonas": {}, "avisos": []}
    for s in P["estaciones"]:
        if "min" in s:
            z = por_concello.get(s["min"]) or []
            if not z: continue
            f = dict(z[0]); f["nombre"] = f"{f['rotulo'].title()} · {CONCELLOS[s['min']][0]}"; f["url"] = f["mapa"]
        else:
            f = next((dict(x) for x in lista if x["id"] == s["id"]), None)
            if not f:
                # No viene en esta respuesta: se conserva el ultimo precio conocido, marcado.
                f = previo.get(s["clave"])
                if not f: continue
                f = dict(f, sin_dato_nuevo=True)
                out["estaciones"][s["clave"]] = f
                print(P["ruta"] or "/", s["clave"], "-> sin dato nuevo; se mantiene", f.get("precio"), "visto", f.get("visto", "?"))
                continue
            f["nombre"], f["url"] = s["nombre"], s["url"]
        f["visto"] = now
        out["estaciones"][s["clave"]] = f
        print(P["ruta"] or "/", s["clave"], "->", f["rotulo"], f["direccion"], f["precio"])
    if not out["estaciones"]:
        print(now, P["ruta"] or "/", "ninguna gasolinera encontrada; se mantiene el ultimo archivo"); continue

    mias = {s["id"] for s in out["estaciones"].values()}
    mejor = min(s["precio"] for s in out["estaciones"].values())
    for k in P["zonas"]:
        z = [dict(f, mia=f["id"] in mias) for f in por_concello.get(k) or []]
        if not z: continue
        out["zonas"][k] = {"nombre": CONCELLOS[k][0], "total": len(z), "media": round(sum(f["precio"] for f in z) / len(z), 3), "top": z[:TOP]}
        m = z[0]
        if not m["mia"] and m["precio"] <= mejor - AVISO:
            out["avisos"].append({**m, "zona": CONCELLOS[k][0], "ahorro": round(mejor - m["precio"], 3)})
            print("AVISO", P["ruta"] or "/", CONCELLOS[k][0], m["rotulo"], m["direccion"], m["precio"])

    os.makedirs(carpeta, exist_ok=True)
    with open(dest + ".tmp", "w") as fh: json.dump(out, fh, ensure_ascii=False)
    os.replace(dest + ".tmp", dest)

with open(ESTADO + ".tmp", "w") as fh: json.dump(estado, fh)
os.replace(ESTADO + ".tmp", ESTADO)
