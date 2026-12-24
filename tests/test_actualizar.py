"""Ejecuta actualizar.py entero contra un Ministerio falso, sin red."""
import contextlib
import io
import json
import os
import pathlib
import runpy
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "updater"))
SCRIPT = str(RAIZ / "updater" / "actualizar.py")


def eess(id_, rotulo, municipio, precio, provincia="15"):
    return {"IDEESS": id_, "Rótulo": rotulo, "Dirección": "CALLE 1", "Municipio": municipio, "IDProvincia": provincia,
            "PrecioProducto": precio, "Latitud": "43,3", "Longitud (WGS84)": "-8,4", "Horario": "L-D: 24H"}


FIJAS = [eess("249", "GV OIL", "Teo", "1,299"),
         eess("15064", "PLENERGY", "Santiago de Compostela", "1,277"),
         eess("645", "CARBUGAL COLISEUM", "Coruña (A)", "1,310")]
RESTO = [eess(str(1000 + i), "OTRA", "Coruña (A)", f"1,4{i:02d}") for i in range(40)] + \
        [eess("2000", "PETROPRIX", "Arteixo", "1,369")]
COMPLETA = RESTO + FIJAS
MADRID = [eess(str(5000 + i), "OTRA", "Madrid", "1,500", "28") for i in range(20)]
DIA = 86400


class Ministerio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.datos = pathlib.Path(tmp.name)

        self.reloj = 1_800_000_000

    def pasada(self, lista, provincia=None, pasan=1800):
        """Una actualización. `lista` es la respuesta nacional y `provincia`, la de A Coruña."""
        self.reloj += pasan

        def urlopen(req, timeout=0):
            if "Productos" in req.full_url:
                d = [{"IDProducto": "1", "NombreProducto": "Gasolina 95 E5"},
                     {"IDProducto": "4", "NombreProducto": "Gasóleo A habitual"}]
            else:
                d = {"Fecha": "24/12/2026 21:00:04",
                     "ListaEESSPrecio": (provincia or []) if "Provincia" in req.full_url else lista}
            return contextlib.closing(io.BytesIO(json.dumps(d).encode()))
        with mock.patch.dict(os.environ, DATOS=str(self.datos)), \
             mock.patch("urllib.request.urlopen", urlopen), \
             mock.patch("time.time", lambda: self.reloj), \
             contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(SCRIPT)

    def sql(self, consulta):
        with contextlib.closing(sqlite3.connect(self.datos / "historial.db")) as con:
            return con.execute(consulta).fetchall()

    def leer(self, ruta=""):
        return json.loads((self.datos / "public" / ruta / "gasolina.json").read_text(encoding="utf-8"))

    def test_formato_que_lee_el_widget(self):
        self.pasada(COMPLETA)
        j = self.leer()
        self.assertEqual(j["fecha"], "24/12/2026 21:00:04")
        self.assertEqual({k: v["precio"] for k, v in j["estaciones"].items()},
                         {"gvoil": 1.299, "plenergy": 1.277, "carbugal": 1.310})

    def test_abu_lleva_la_mas_barata_de_cada_concello(self):
        self.pasada(COMPLETA)
        self.assertEqual({k: v["id"] for k, v in self.leer("abu")["estaciones"].items()},
                         {"coruna": "645", "arteixo": "2000", "santiago": "15064"})

    def test_aviso_de_mas_barata(self):
        self.pasada(COMPLETA + [eess("3000", "LOWCOST", "Teo", "1,200")])
        self.assertEqual([a["id"] for a in self.leer()["avisos"]], ["3000"])

    def test_lista_vacia_no_toca_nada(self):
        self.pasada(COMPLETA)
        antes = self.leer(), self.leer("abu")
        self.pasada([])
        self.assertEqual((self.leer(), self.leer("abu")), antes)

    def test_lista_incompleta_actualiza_solo_lo_que_trae(self):
        self.pasada(COMPLETA)
        self.pasada([eess("249", "GV OIL", "Teo", "1,250")])
        j = self.leer()["estaciones"]
        self.assertEqual({k: v["precio"] for k, v in j.items()}, {"gvoil": 1.250, "plenergy": 1.277, "carbugal": 1.310})
        self.assertEqual([k for k, v in j.items() if v.get("sin_dato_nuevo")], ["plenergy", "carbugal"])
        self.assertEqual(self.leer()["zonas"]["coruna"]["total"], 41)

    def test_precio_igual_no_escribe_en_el_historial(self):
        for _ in range(5):
            self.pasada(COMPLETA)
        self.assertEqual(self.sql("SELECT COUNT(*) FROM cambios"), [(len(COMPLETA) * 2,)])
        desde, visto = self.sql("SELECT desde, visto FROM actual WHERE gasolinera = 249 AND carburante = 1")[0]
        self.assertEqual(visto - desde, 4 * 1800)

    def test_cambio_de_precio_queda_en_el_historial(self):
        self.pasada(COMPLETA)
        self.pasada(RESTO + FIJAS[1:] + [eess("249", "GV OIL", "Teo", "1,319")])
        self.assertEqual(self.sql("SELECT precio FROM cambios WHERE gasolinera = 249 AND carburante = 1 ORDER BY detectado"),
                         [(1299,), (1319,)])

    def test_tres_dias_sin_aparecer_deja_de_contar(self):
        barata = eess("3000", "LOWCOST", "Teo", "1,200")
        self.pasada(COMPLETA + [barata])
        self.pasada(COMPLETA, pasan=2 * DIA)
        self.assertEqual([a["id"] for a in self.leer()["avisos"]], ["3000"])
        self.pasada(COMPLETA, pasan=2 * DIA)
        self.assertEqual(self.leer()["avisos"], [])
        self.assertEqual(self.sql("SELECT COUNT(*) FROM cambios WHERE gasolinera = 3000"), [(2,)])   # el historial sigue
        self.pasada(COMPLETA + [barata])
        self.assertEqual([a["id"] for a in self.leer()["avisos"]], ["3000"])                          # y si vuelve, cuenta

    def test_ministerio_caido_varios_dias_no_caduca_nada(self):
        self.pasada(COMPLETA)
        self.pasada([], pasan=5 * DIA)
        self.pasada(RESTO[:5] + FIJAS[:1])      # vuelve, pero a medias
        self.assertEqual(self.leer()["zonas"]["coruna"]["total"], 41)

    def test_una_fija_se_muestra_siempre(self):
        self.pasada(COMPLETA)
        self.pasada(RESTO + FIJAS[:2], pasan=10 * DIA)
        c = self.leer()["estaciones"]["carbugal"]
        self.assertEqual((c["precio"], c["sin_dato_nuevo"]), (1.310, True))

    def test_guarda_toda_espana_y_no_la_mezcla(self):
        self.pasada(COMPLETA + MADRID + [eess("6000", "OTRA", "Teo", "0,900", "28")])
        self.assertEqual(self.sql("SELECT COUNT(*) FROM gasolineras WHERE provincia = 28"), [(21,)])
        self.assertEqual(self.leer()["avisos"], [])

    def test_si_falla_la_nacional_usa_la_provincia(self):
        self.pasada(COMPLETA + MADRID)
        for nacional in ([], MADRID):
            self.pasada(nacional, provincia=RESTO + FIJAS[1:] + [eess("249", "GV OIL", "Teo", "1,111")])
            self.assertEqual(self.leer()["estaciones"]["gvoil"]["precio"], 1.111)

    def test_ultimo_cambio(self):
        self.pasada(COMPLETA)
        inicio = self.reloj
        self.pasada(COMPLETA[:-3] + [eess("249", "GV OIL", "Teo", "1,250")] + FIJAS[1:])
        j = self.leer()["estaciones"]
        self.assertEqual((j["gvoil"]["cambio"], j["gvoil"]["cambio_exacto"]), (self.reloj, True))
        self.assertEqual((j["plenergy"]["cambio"], j["plenergy"]["cambio_exacto"]), (inicio, False))   # "al menos desde"
        h = json.loads((self.datos / "public/historial/1/249.json").read_text())
        self.assertEqual(h, [[inicio, 1299], [self.reloj, 1250]])

    def test_cada_perfil_tiene_su_pagina(self):
        for p in self.pasada(COMPLETA)["PERFILES"]:
            self.assertTrue((RAIZ / "web/public" / p["ruta"] / "index.html").is_file(), p["ruta"] or "/")


class Bucle(unittest.TestCase):
    def test_espera_hasta_la_media_hora(self):
        import bucle
        self.assertEqual(bucle.espera(0), 1800)
        self.assertEqual(bucle.espera(1799), 1)
        self.assertEqual(bucle.espera(1800 + 60), 1740)


if __name__ == "__main__":
    unittest.main()
