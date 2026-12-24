# Tu widget

Cada perfil tiene sus datos en `https://gasoil.thehashcode.org/<apodo>/gasolina.json`. Se actualizan
cada 30 minutos. Pégale esto a tu Claude, con tu apodo:

> Hazme un widget para la pantalla de inicio con los precios de mis gasolineras. Los datos están en
> https://gasoil.thehashcode.org/APODO/gasolina.json y el formato, en
> https://github.com/vps-didac/gasolina/blob/main/WIDGET.md
> Ordénalas de más barata a más cara, destaca la primera, enseña la fecha del dato y pon un botón para actualizar.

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
| `avisos` | Gasolineras más baratas cerca de las tuyas: `rotulo`, `direccion`, `precio`, `zona`, `ahorro` |

Sin plan de Claude también puedes tenerla a mano: abre tu página en el móvil y añádela a la pantalla de inicio.
