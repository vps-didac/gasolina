# gasolina

Precios oficiales de carburante de la provincia de A Coruña, publicados en
`gasoil.thehashcode.org`. Los datos salen de la API del Ministerio cada 30 minutos.

```
updater/   actualizar.py consulta el Ministerio y escribe un gasolina.json por perfil;
           bd.py guarda los precios de toda España en SQLite;
           bucle.py lo lanza a las :00 y :30
perfiles/  un archivo por página
web/       nginx con las páginas (app.js, editor.js y estilo.css son comunes); sirve del volumen los
           gasolina.json, todas.json (buscador) y el historial de cada gasolinera para las gráficas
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

## Lo que se guarda en el cliente

Los descuentos de la calculadora (%, céntimos, saldo) y la marca «Tengo Club Carrefour» se guardan
solo en el `localStorage` del navegador. No llegan al servidor ni al repositorio.

Los porcentajes públicos de los clubes están en `CLUBES`, al principio de `web/public/app.js`. Si Carrefour
cambia el suyo, se cambia ahí y afecta a todas las páginas.

## Uso

```bash
docker logs --tail 40 gasolina-updater                  # qué pasó en las últimas pasadas
docker exec gasolina-updater python actualizar.py       # forzar una actualización
docker exec gasolina-updater python bd.py               # resumen de la base de datos
docker exec gasolina-updater python bd.py 249           # historial de una gasolinera
python -m unittest discover -s tests                    # tests, sin instalar nada
```

Cada push a `main` pasa los tests y se despliega solo (ver `vps-didac/plantilla-vps`).

## Añadir una página

Un archivo en `perfiles/`; la página se crea sola. Está explicado en [perfiles/README.md](perfiles/README.md).
Al pie de cada página, **Editar esta página** y **Hazte la tuya** abren un editor (`web/public/editor.js`) que
prepara el texto del archivo para un agente o para GitHub. No guarda nada en el servidor.

Antes de aceptar una PR de otra persona, mira en **Files changed** que solo haya un `perfiles/<apodo>.toml`.
La comprobación **Solo añade o edita perfiles** avisa si hay algo más: ese código se ejecutaría en el VPS y hay
que revisarlo entero.

## Ojo

- La API falla a menudo: errores 503, listas vacías y listas a medias. Lo que viene se
  actualiza y lo que falta conserva su último precio (`sin_dato_nuevo` en las gasolineras fijas).
- Hay widgets que leen los `gasolina.json`. No cambies los campos de [WIDGET.md](WIDGET.md) ni las `clave` de `perfiles/principal.toml`.
- `perfil` en el `gasolina.json` es el perfil tal como está escrito, para que el editor lo cargue. `clubes` avisa de los descuentos de club del perfil.

Licencia MIT.
