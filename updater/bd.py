"""Base de datos de precios (SQLite, un solo archivo: $DATOS/historial.db).

Los precios van en milésimas (1319 = 1,319 €/L) y las horas en segundos Unix (UTC):
ocupan unas cinco veces menos que guardados como texto.

Para mirarla desde el VPS:
    docker exec gasolina-updater python bd.py          resumen
    docker exec gasolina-updater python bd.py 249      historial de una gasolinera
"""
import datetime
import os
import sqlite3
import sys

DIAS_SIN_DATO = 3   # tras estos días sin aparecer, una gasolinera deja de contar
MINIMO = 0.9        # una provincia con menos del 90 % de sus gasolineras viene incompleta

ESQUEMA = """
-- Ficha de cada gasolinera.
CREATE TABLE IF NOT EXISTS gasolineras (
  id INTEGER PRIMARY KEY,
  rotulo TEXT, direccion TEXT, municipio TEXT, provincia INTEGER,
  horario TEXT, lat REAL, lon REAL
);

-- Historial: una fila SOLO cuando cambia el precio. Es la tabla que crece.
CREATE TABLE IF NOT EXISTS cambios (
  gasolinera INTEGER, carburante INTEGER, detectado INTEGER, precio INTEGER,
  PRIMARY KEY (gasolinera, carburante, detectado)
) WITHOUT ROWID;

-- Situación actual: UNA fila por gasolinera y carburante, que se sobrescribe. No crece.
CREATE TABLE IF NOT EXISTS actual (
  gasolinera INTEGER, carburante INTEGER,
  precio INTEGER,
  desde INTEGER,     -- cuándo se detectó este precio
  visto INTEGER,     -- última lista en la que vino
  PRIMARY KEY (gasolinera, carburante)
) WITHOUT ROWID;

-- Última vez que cada provincia llegó completa.
CREATE TABLE IF NOT EXISTS completas (
  carburante INTEGER, provincia INTEGER, cuando INTEGER,
  PRIMARY KEY (carburante, provincia)
) WITHOUT ROWID;

-- Identificador de cada carburante, por si falla la consulta de productos.
CREATE TABLE IF NOT EXISTS carburantes (nombre TEXT PRIMARY KEY, id INTEGER);
"""

# Cuenta si se vio como mucho DIAS_SIN_DATO días antes de la última lista completa de su
# provincia. No se compara con el reloj: si el Ministerio pasa días caído, no caduca nada.
VIGENTE = f"a.visto >= c.cuando - {DIAS_SIN_DATO * 86400}"
# "exacto" = se ha visto el cambio a este precio. Si solo hay un registro, el precio es
# anterior al historial y "desde" es un mínimo ("sin cambios desde al menos...").
CAMPOS = """g.*, a.precio, a.desde, a.visto, a.desde > (SELECT MIN(h.detectado) FROM cambios h
  WHERE h.gasolinera = a.gasolinera AND h.carburante = a.carburante) AS exacto"""
DESDE_ACTUAL = """FROM actual a
  JOIN gasolineras g ON g.id = a.gasolinera
  JOIN completas c ON c.carburante = a.carburante AND c.provincia = g.provincia"""


def abrir(datos):
    con = sqlite3.connect(os.path.join(datos, "historial.db"), timeout=30)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode = WAL")      # leer y escribir a la vez sin bloquearse
    con.execute("PRAGMA synchronous = NORMAL")
    con.executescript(ESQUEMA)
    return con


def guardar(con, carburante, lista, ahora):
    """Guarda una lista, completa o no. Devuelve (cambios de precio, provincias incompletas).

    Lo que viene se actualiza; lo que no viene se queda como estaba.
    """
    lista = list({e["id"]: e for e in lista}.values())
    with con:   # una transacción: o entra todo o no entra nada
        vigentes = dict(con.execute(
            f"SELECT g.provincia, COUNT(*) {DESDE_ACTUAL} WHERE a.carburante = ? AND {VIGENTE} GROUP BY 1",
            (carburante,)).fetchall())
        antes = {r["gasolinera"]: r["precio"] for r in con.execute(
            "SELECT gasolinera, precio FROM actual WHERE carburante = ?", (carburante,))}
        nuevos = [e for e in lista if antes.get(e["id"]) != e["precio"]]
        iguales = [e for e in lista if antes.get(e["id"]) == e["precio"]]

        con.executemany(
            """INSERT INTO gasolineras VALUES (:id, :rotulo, :direccion, :municipio, :provincia, :horario, :lat, :lon)
               ON CONFLICT (id) DO UPDATE SET rotulo = excluded.rotulo, direccion = excluded.direccion,
                 municipio = excluded.municipio, provincia = excluded.provincia,
                 horario = excluded.horario, lat = excluded.lat, lon = excluded.lon
               WHERE (rotulo, direccion, municipio, provincia, horario, lat, lon) IS NOT
                 (excluded.rotulo, excluded.direccion, excluded.municipio, excluded.provincia,
                  excluded.horario, excluded.lat, excluded.lon)""", lista)

        # Precio nuevo: fila en el historial y ficha actual puesta al día.
        con.executemany("INSERT OR REPLACE INTO cambios VALUES (?, ?, ?, ?)",
                        [(e["id"], carburante, ahora, e["precio"]) for e in nuevos])
        con.executemany("INSERT OR REPLACE INTO actual VALUES (?, ?, ?, ?, ?)",
                        [(e["id"], carburante, e["precio"], ahora, ahora) for e in nuevos])
        # Mismo precio: solo se apunta que se ha vuelto a ver.
        con.executemany("UPDATE actual SET visto = ? WHERE gasolinera = ? AND carburante = ?",
                        [(ahora, e["id"], carburante) for e in iguales])

        vienen = {}
        for e in lista:
            vienen[e["provincia"]] = vienen.get(e["provincia"], 0) + 1
        completas = [p for p, n in vienen.items() if n >= vigentes.get(p, 0) * MINIMO]
        con.executemany("INSERT OR REPLACE INTO completas VALUES (?, ?, ?)",
                        [(carburante, p, ahora) for p in completas])
    return len(nuevos), sorted((set(vigentes) | set(vienen)) - set(completas))


def vigentes(con, carburante, provincia):
    """Gasolineras que cuentan para clasificaciones y avisos, de más barata a más cara."""
    return con.execute(
        f"SELECT {CAMPOS} {DESDE_ACTUAL} "
        f"WHERE a.carburante = ? AND g.provincia = ? AND {VIGENTE} ORDER BY a.precio, g.id",
        (carburante, provincia)).fetchall()


def una(con, carburante, gasolinera):
    """Una gasolinera concreta, aunque lleve tiempo sin aparecer."""
    return con.execute(f"SELECT {CAMPOS} FROM actual a JOIN gasolineras g ON g.id = a.gasolinera "
                       "WHERE a.carburante = ? AND a.gasolinera = ?", (carburante, gasolinera)).fetchone()


def municipios(con):
    """{provincia: {municipio: [{id, rotulo, direccion}]}} de las gasolineras que cuentan."""
    out = {}
    for r in con.execute(f"""SELECT id, rotulo, direccion, municipio, provincia FROM gasolineras WHERE id IN
          (SELECT a.gasolinera {DESDE_ACTUAL} WHERE {VIGENTE})
          ORDER BY provincia, municipio, id"""):
        out.setdefault(r["provincia"], {}).setdefault(r["municipio"], []).append(
            {"id": r["id"], "rotulo": r["rotulo"], "direccion": r["direccion"]})
    return out


def historial(con, carburante, gasolinera):
    """Cambios de precio de una gasolinera: [[segundos Unix, milésimas], ...]."""
    return [list(r) for r in con.execute(
        "SELECT detectado, precio FROM cambios WHERE gasolinera = ? AND carburante = ? ORDER BY detectado",
        (gasolinera, carburante))]


def _hora(s):
    return datetime.datetime.fromtimestamp(s, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def main(args):
    datos = os.environ.get("DATOS", "/datos")
    con = abrir(datos)
    nombres = {r["id"]: r["nombre"] for r in con.execute("SELECT * FROM carburantes")}
    if args:
        for r in con.execute("SELECT * FROM cambios WHERE gasolinera = ? ORDER BY carburante, detectado", (args[0],)):
            print(_hora(r["detectado"]), f"{r['precio'] / 1000:.3f}", nombres.get(r["carburante"], r["carburante"]))
        return
    print("Tamaño:", round(os.path.getsize(os.path.join(datos, "historial.db")) / 1e6, 1), "MB")
    print("Gasolineras:", con.execute("SELECT COUNT(*) FROM gasolineras").fetchone()[0])
    for r in con.execute("SELECT carburante, COUNT(*) n, MAX(detectado) u FROM cambios GROUP BY 1"):
        print(f"{nombres.get(r['carburante'], r['carburante'])}: {r['n']} precios guardados, último cambio {_hora(r['u'])}")


if __name__ == "__main__":
    main(sys.argv[1:])
