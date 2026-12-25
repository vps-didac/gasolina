# Tu widget

Este es el nuestro, «Mi depósito», en iPhone. El fondo es el tanque: marcas a mano cuánta gasolina te queda y te
dice cuánto cuesta llenar hoy en cada una de tus gasolineras. Los precios de la imagen son de ejemplo.

![Widget «Mi depósito» en tres tamaños: nivel a la mitad y coste de llenar en tres gasolineras](docs/widget.png)

- **− y +** bajan o suben el nivel, de octavo en octavo.
- **Tocar una gasolinera** apunta que has llenado ahí: guarda la fecha, los litros y el coste, y deja el depósito lleno.
  En el pequeño, tocarla pasa a la siguiente.
- **El botón de la web** se pone naranja cuando hay una gasolinera más barata cerca.

## Pídele uno a tu Claude

Primero necesitas [tu página](perfiles/README.md): el widget lee sus datos. Después pégale esto a tu Claude,
cambiando `APODO` y `45` por los litros de tu depósito:

> Hazme un widget para la pantalla de inicio del móvil llamado «Mi depósito»: cuánta gasolina me queda y cuánto
> cuesta llenar hoy en cada una de mis gasolineras.
>
> **Datos:** https://gasoil.thehashcode.org/APODO/gasolina.json. Se actualizan cada 30 minutos. Los campos están
> explicados en https://github.com/vps-didac/gasolina/blob/main/WIDGET.md. Usa las gasolineras que haya en
> `estaciones`, sin escribir sus nombres en el código, de más barata a más cara. Si falla la carga, deja los
> últimos precios.
>
> **Depósito:** caben 45 litros. El nivel lo marco yo, en octavos, con botones − y +. El fondo del widget es el
> tanque: un líquido con una onda suave que sube y baja con el nivel. Enseña la fracción (½, ¾…) y los litros
> aproximados.
>
> **Gasolineras:** para cada una, el precio por litro y lo que costaría llenar lo que falta. La más barata, en verde.
>
> **Apuntar un llenado:** al tocar una gasolinera, guarda la fecha, los litros que faltaban, el precio y el coste, y
> pon el depósito lleno. Con el depósito ya lleno no apuntes nada. Quiero poder deshacer el último.
>
> **Pequeño:** el nivel con el botón −, y una sola gasolinera; al tocarla pasa a la siguiente, sin apuntar nada.
>
> **Mediano:** el nivel con − y +, todas las gasolineras, y la hora del dato oficial y de la última lectura; al
> tocar las horas, actualiza. Avísame si el dato oficial tiene más de 3 horas.
>
> **Grande:** además, un medidor de 8 segmentos, el gasto de este mes y un botón para actualizar. Si hay un tamaño
> mayor, añade el historial de llenados.
>
> **Web:** un botón que abra https://gasoil.thehashcode.org/APODO/ en mediano y grande. Ponlo naranja si `avisos`
> no está vacío.
>
> **Estilo:** tranquilo. Verde agua muy claro de día y verde petróleo de noche, líquido en verde jade y coral cuando
> esté vacío.

Cambia lo que quieras: otros colores, sin historial o solo los precios.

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
| `clubes` | Descuentos de club del perfil, por ejemplo `["carrefour"]`. Puede no venir |
| `perfil` | El perfil tal como está escrito: `idioma`, `carburante`, `municipios`, `gasolineras`, `clubes`. Lo usa el editor de la web |
