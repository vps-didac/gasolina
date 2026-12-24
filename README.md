# gasolina

Precios oficiales de carburante de la provincia de A Coruña, publicados en
`gasoil.thehashcode.org`. Los datos salen de la API del Ministerio cada 30 minutos.

```
updater/   actualizar.py consulta el Ministerio y escribe un gasolina.json por perfil;
           bd.py guarda los precios de toda España en SQLite;
           bucle.py lo lanza a las :00 y :30
web/       nginx con las páginas (app.js y estilo.css son comunes); sirve del volumen los
           gasolina.json y el historial de cada gasolinera para las gráficas
tests/     el actualizador entero contra un Ministerio falso
deploy.sh  cómo se levanta en el VPS
```

| Contenedor | Qué hace | Red |
|---|---|---|
| `gasolina-web` | nginx | `127.0.0.1:8787`, publicado por el túnel |
| `gasolina-updater` | consulta precios | solo salida |

Los datos viven en `/home/ubuntu/apps/datos/gasolina`, fuera del repositorio.

## Base de datos

`historial.db`, un archivo SQLite. Las tablas están explicadas en `updater/bd.py`.

- `cambios` solo gana una fila cuando un precio cambia. En `actual` hay una fila por
  gasolinera y carburante, que se sobrescribe.
- Una gasolinera que lleva 3 días sin aparecer deja de contar para clasificaciones y avisos,
  pero conserva su historial. Los días se cuentan hasta la última lista completa de su
  provincia, así que una caída del Ministerio no hace caducar nada.

## Uso

```bash
docker logs --tail 40 gasolina-updater                  # qué pasó en las últimas pasadas
docker exec gasolina-updater python actualizar.py       # forzar una actualización
docker exec gasolina-updater python bd.py               # resumen de la base de datos
docker exec gasolina-updater python bd.py 249           # historial de una gasolinera
python -m unittest discover -s tests                    # tests, sin instalar nada
```

Cada push a `main` pasa los tests y se despliega solo (ver `vps-didac/plantilla-vps`).

## Añadir un perfil

1. Copia un bloque de `PERFILES` en `updater/actualizar.py` y cambia la ruta, el idioma
   (`es` o `gl`), el carburante y los concellos. Si falta un concello, añádelo a `CONCELLOS`.
2. Crea `web/public/<ruta>/index.html` copiando el de `abu`, y cambia el título.

## Ojo

- La API falla a menudo: errores 503, listas vacías y listas a medias. Lo que viene se
  actualiza y lo que falta conserva su último precio (`sin_dato_nuevo` en las gasolineras fijas).
- Un widget de iPhone lee `/gasolina.json` (`fecha` y `estaciones.*.precio`). No cambies esas claves.
