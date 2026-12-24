"""Ejecuta actualizar.py entero contra un Ministerio falso, sin red."""
import contextlib
import io
import json
import os
import pathlib
import runpy
import sys
import tempfile
import unittest
from unittest import mock

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "updater"))
SCRIPT = str(RAIZ / "updater" / "actualizar.py")


def eess(id_, rotulo, municipio, precio):
    return {"IDEESS": id_, "Rótulo": rotulo, "Dirección": "CALLE 1", "Municipio": municipio,
            "PrecioProducto": precio, "Latitud": "43,3", "Longitud (WGS84)": "-8,4", "Horario": "L-D: 24H"}


FIJAS = [eess("249", "GV OIL", "Teo", "1,299"),
         eess("15064", "PLENERGY", "Santiago de Compostela", "1,277"),
         eess("645", "CARBUGAL COLISEUM", "Coruña (A)", "1,310")]
RESTO = [eess(str(1000 + i), "OTRA", "Coruña (A)", f"1,4{i:02d}") for i in range(40)] + \
        [eess("2000", "PETROPRIX", "Arteixo", "1,369")]
COMPLETA = RESTO + FIJAS


class Ministerio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.datos = pathlib.Path(tmp.name)

    def pasada(self, lista):
        def urlopen(req, timeout=0):
            if "Productos" in req.full_url:
                d = [{"IDProducto": "1", "NombreProducto": "Gasolina 95 E5"},
                     {"IDProducto": "4", "NombreProducto": "Gasóleo A habitual"}]
            else:
                d = {"Fecha": "24/12/2026 21:00:04", "ListaEESSPrecio": lista}
            return contextlib.closing(io.BytesIO(json.dumps(d).encode()))
        with mock.patch.dict(os.environ, DATOS=str(self.datos)), \
             mock.patch("urllib.request.urlopen", urlopen), \
             contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(SCRIPT)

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

    def test_lista_vacia_o_incompleta_no_toca_nada(self):
        self.pasada(COMPLETA)
        antes = self.leer(), self.leer("abu")
        for lista in ([], RESTO[:10] + FIJAS[:1]):
            self.pasada(lista)
            self.assertEqual((self.leer(), self.leer("abu")), antes)

    def test_si_falta_una_fija_conserva_su_precio(self):
        self.pasada(COMPLETA)
        self.pasada(RESTO + FIJAS[:2])
        c = self.leer()["estaciones"]["carbugal"]
        self.assertEqual((c["precio"], c["sin_dato_nuevo"]), (1.310, True))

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
