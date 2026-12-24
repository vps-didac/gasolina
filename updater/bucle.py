"""Ejecuta actualizar.py al arrancar y después a las :00 y :30 (sustituye al cron).

Cada pasada va en un proceso aparte: si una falla o se cuelga, la siguiente sale igual.
"""
import os
import subprocess
import sys
import time

CADA = 30 * 60          # segundos
TOPE = 10 * 60          # una pasada no puede durar más que esto
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "actualizar.py")


def pasada():
    try:
        r = subprocess.run([sys.executable, SCRIPT], timeout=TOPE)
        if r.returncode:
            print("actualizar.py ha terminado con código", r.returncode, flush=True)
    except subprocess.TimeoutExpired:
        print(f"actualizar.py lleva más de {TOPE} s; se corta", flush=True)


def espera(ahora):
    """Segundos hasta la siguiente media hora en punto."""
    return CADA - ahora % CADA


if __name__ == "__main__":
    while True:
        pasada()
        time.sleep(espera(time.time()))
