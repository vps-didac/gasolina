# Tu widget

Este es el nuestro, en iPhone: pequeño, mediano y grande, en claro y en oscuro. Los precios son de ejemplo.

![Widget con la gasolinera más barata en verde y las otras dos con la diferencia por litro](docs/widget.png)

## Pídele uno a tu Claude

Primero necesitas [tu página](perfiles/README.md): el widget lee sus datos. Después pégale esto a tu Claude,
cambiando `APODO` y los litros de tu depósito:

> Hazme un widget para la pantalla de inicio del móvil que compare el precio de mis gasolineras.
>
> **Datos:** https://gasoil.thehashcode.org/APODO/gasolina.json. Se actualizan cada 30 minutos. Los campos están
> explicados en https://github.com/vps-didac/gasolina/blob/main/WIDGET.md. Usa todas las gasolineras que haya
> en `estaciones`, sin escribir sus nombres en el código, y ordénalas de más barata a más cara.
>
> **Pequeño:** la más barata con su precio en grande y, debajo, cuánto más cuestan las otras por litro.
>
> **Mediano:** además, la fecha del dato y una barra por cada una de las otras, más llena cuanto más cara.
>
> **Grande:** además, lo que ahorro al llenar 45 litros en la más barata y un botón que abra
> https://gasoil.thehashcode.org/APODO/. Si `lejos` es `true`, no enseñes el ahorro.
>
> **En todos:** un botón para actualizar. Al tocar una gasolinera, en mediano y grande, abre su `url`.
> Si una tiene `sin_dato_nuevo`, indícalo. Si falla la carga, deja los últimos precios.
>
> **Estilo:** fondo verde petróleo, precio más barato en verde jade y los demás en coral. Con modo claro y oscuro.

El estilo es lo más fácil de cambiar: di otros colores o pide que se parezca a otra cosa.

**¿No puedes crear widgets?** Abre tu página en el móvil y añádela a la pantalla de inicio.

## Formato

Estos campos no van a cambiar. Puede haber otros; ignóralos.

| Campo | Qué es |
|---|---|
| `titulo` | «Gasolina 95» o «Gasóleo» |
| `fecha` | Fecha del dato oficial, `24/12/2026 21:00:04`, hora de la península |
| `estaciones` | Objeto con una entrada por gasolinera |
| `estaciones.*.nombre` | Nombre para mostrar |
| `estaciones.*.precio` | Precio en €/L, como número: `1.319` |
| `estaciones.*.url` | Enlace al mapa |
| `estaciones.*.sin_dato_nuevo` | `true` si es el último precio conocido y no uno de la última lista |
| `lejos` | `true` si hay más de 100 km entre tus gasolineras: no tiene sentido hablar de ahorro |
| `avisos` | Gasolineras más baratas cerca de las tuyas: `rotulo`, `direccion`, `precio`, `zona`, `ahorro` |
