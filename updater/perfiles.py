"""Perfiles: un archivo perfiles/<nombre>.toml por página. Las reglas están en perfiles/README.md.

    python updater/perfiles.py      comprueba todos los perfiles
"""
import difflib
import json
import os
import pathlib
import re
import sys
import tomllib
import unicodedata
import urllib.request

WEB = "https://gasoil.thehashcode.org"
MAXIMO = 3
IDIOMAS = ("es", "gl")
CARBURANTES = {   # como se escribe en el perfil -> (nombre del Ministerio, título de la página)
    "gasolina 95": ("Gasolina 95 E5", "Gasolina 95"),
    "gasóleo A": ("Gasóleo A habitual", "Gasóleo"),
}
CLUBES = ("carrefour",)   # el porcentaje de cada uno está en web/public/app.js
RESERVADOS = {"historial", "gasolineras", "municipios", "healthz"}   # rutas que ya usa la web
CORTOS = {"Santiago de Compostela": "Santiago"}
PROVINCIAS = dict(enumerate(
    "Álava,Albacete,Alicante,Almería,Ávila,Badajoz,Baleares,Barcelona,Burgos,Cáceres,Cádiz,Castellón,Ciudad Real,"
    "Córdoba,A Coruña,Cuenca,Girona,Granada,Guadalajara,Gipuzkoa,Huelva,Huesca,Jaén,León,Lleida,La Rioja,Lugo,"
    "Madrid,Málaga,Murcia,Navarra,Ourense,Asturias,Palencia,Las Palmas,Pontevedra,Salamanca,Santa Cruz de Tenerife,"
    "Cantabria,Segovia,Sevilla,Soria,Tarragona,Teruel,Toledo,Valencia,Valladolid,Bizkaia,Zamora,Zaragoza,Ceuta,"
    "Melilla".split(","), start=1))


class Error(Exception):
    pass


def bonito(nombre):
    """'Coruña (A)', como lo escribe el Ministerio -> 'A Coruña'."""
    m = re.fullmatch(r"(.+?) \(([^)]+)\)", nombre.strip())
    if not m:
        return nombre.strip()
    return m[2] + ("" if m[2].endswith("'") else " ") + m[1]


def plano(texto):
    """Para comparar sin tildes ni mayúsculas."""
    return unicodedata.normalize("NFD", str(texto)).encode("ascii", "ignore").decode().lower().strip()


def slug(texto):
    return re.sub(r"[^a-z0-9]+", "-", plano(texto)).strip("-")


def buscar(texto, municipios):
    """'Pinto' o 'Sada, Navarra' -> (nombre, provincia). `municipios` es {nombre: [provincias]}."""
    nombre, _, prov = (p.strip() for p in texto.partition(","))
    igual = [(m, p) for m, ps in municipios.items() if plano(m) == plano(nombre)
             for p in ps if not prov or plano(PROVINCIAS.get(p, "")) == plano(prov)]
    if len(igual) == 1:
        return igual[0]
    if igual:
        raise Error(f"hay varios municipios «{nombre}»: escribe " + " o ".join(f"«{m}, {PROVINCIAS.get(p, p)}»" for m, p in igual))
    parecidos = {plano(m): m for m in municipios}
    cerca = [parecidos[c] for c in difflib.get_close_matches(plano(nombre), parecidos, n=3, cutoff=0.6)]
    raise Error(f"no hay gasolineras en «{texto}»" + (f". ¿Querías decir {' o '.join(f'«{c}»' for c in cerca)}?" if cerca else ""))


def leer(ruta):
    """Lee un perfil y comprueba el formato (no si los municipios existen)."""
    ruta = pathlib.Path(ruta)
    nombre = ruta.stem
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,29}", nombre):
        raise Error("el nombre del archivo solo puede llevar minúsculas sin tildes, números y guiones (de 2 a 30)")
    if nombre in RESERVADOS:
        raise Error(f"«{nombre}» no se puede usar como nombre")
    try:
        d = tomllib.loads(ruta.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise Error(f"el archivo no se puede leer: {e}")
    sobra = set(d) - {"idioma", "carburante", "municipios", "gasolineras", "clubes"}
    if sobra:
        raise Error(f"no se conoce «{sorted(sobra)[0]}»")
    if d.get("idioma", "es") not in IDIOMAS:
        raise Error("idioma tiene que ser «es» o «gl»")
    carb = next((c for c in CARBURANTES if plano(c) == plano(d.get("carburante", ""))), None)
    if not carb:
        raise Error("carburante tiene que ser " + " o ".join(f"«{c}»" for c in CARBURANTES))
    munis, gas = d.get("municipios"), d.get("gasolineras", [])
    if not isinstance(munis, list) or not 1 <= len(munis) <= MAXIMO or not all(isinstance(m, str) and m.strip() for m in munis):
        raise Error(f"municipios tiene que ser una lista de 1 a {MAXIMO} nombres")
    if not isinstance(gas, list) or len(gas) > MAXIMO:
        raise Error(f"gasolineras tiene que ser una lista de {MAXIMO} como máximo")
    clubes = d.get("clubes", [])
    if not isinstance(clubes, list) or not all(c in CLUBES for c in clubes):
        raise Error("clubes tiene que ser una lista con: " + ", ".join(f"«{c}»" for c in CLUBES))
    fijas = []
    for g in gas:
        g = {"id": g} if isinstance(g, int) else g
        if not isinstance(g, dict) or type(g.get("id")) is not int or set(g) - {"id", "clave", "nombre", "mapa"} \
                or not all(isinstance(v, str) for k, v in g.items() if k != "id"):
            raise Error("cada gasolinera es un número, o { id = 249, nombre = \"Gvoil Teo\" }")
        if not g.get("mapa", "https://").startswith("https://"):
            raise Error("mapa tiene que empezar por https://")
        fijas.append({"clave": str(g["id"]), **g})
    if len({g["id"] for g in fijas}) < len(fijas) or len({g["clave"] for g in fijas}) < len(fijas):
        raise Error("hay una gasolinera repetida")
    return {"nombre": nombre, "ruta": "" if nombre == "principal" else nombre, "idioma": d.get("idioma", "es"),
            "producto": CARBURANTES[carb][0], "titulo": CARBURANTES[carb][1], "municipios": munis, "gasolineras": fijas,
            "clubes": clubes,
            "carburante": carb, "escritas": [{"id": g} if isinstance(g, int) else g for g in gas]}


def leer_todos(carpeta):
    """Devuelve (perfiles, errores). Un perfil mal escrito no afecta a los demás."""
    buenos, errores = [], {}
    for ruta in sorted(pathlib.Path(carpeta).glob("*.toml")):
        try:
            buenos.append(leer(ruta))
        except Error as e:
            errores[ruta.name] = str(e)
    return buenos, errores


def _web(ruta):
    req = urllib.request.Request(f"{WEB}/{ruta}", headers={"User-Agent": "gasolina-ci"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def main():
    carpeta = pathlib.Path(__file__).resolve().parent.parent / "perfiles"
    buenos, errores = leer_todos(carpeta)
    try:
        municipios = _web("municipios.json")
        ids = {g["id"] for p in {p for ps in municipios.values() for p in ps} for m in _web(f"gasolineras/{p}.json").values() for g in m} \
            if any(p["gasolineras"] for p in buenos) else set()
    except Exception as e:   # la web no responde: al menos se ha comprobado el formato
        print(f"::warning::No se ha podido comprobar que municipios y gasolineras existan ({e})")
        municipios = None
    for p in buenos if municipios else []:
        try:
            for m in p["municipios"]:
                buscar(m, municipios)
            for g in p["gasolineras"]:
                if g["id"] not in ids:
                    raise Error(f"no existe la gasolinera {g['id']}")
        except Error as e:
            errores[p["nombre"] + ".toml"] = str(e)
    for archivo, e in sorted(errores.items()):
        print(f"::error file=perfiles/{archivo}::{archivo}: {e}")
    print(f"{len(buenos)} perfiles leídos, {len(errores)} con errores")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
