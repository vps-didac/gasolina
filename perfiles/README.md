# Hazte tu página

Cada archivo de esta carpeta es una página. `pepe.toml` se publica en
`https://gasoil.thehashcode.org/pepe/`.

```toml
idioma     = "es"            # es o gl
carburante = "gasolina 95"   # o "gasóleo A"
municipios = ["Pinto", "Torrejón de Ardoz", "A Coruña"]   # de 1 a 3

# Opcional, hasta 3. Si no las pones, sale la más barata de cada municipio.
gasolineras = [
  { id = 249, nombre = "Gvoil Teo" },
  15064,
]

# Opcional. Si tienes Club Carrefour, la web cuenta su descuento.
clubes = ["carrefour"]
```

## Lo más fácil

Al pie de la web, **Hazte la tuya** o **Editar esta página**: buscas municipios y gasolineras, y te prepara el
texto para tu agente o el archivo para GitHub.

## Cómo pedirla a mano

1. Crea `perfiles/<apodo>.toml` con lo de arriba. El apodo lleva minúsculas sin tildes, números y guiones.
2. Abre una PR que solo añada o cambie ese archivo.
3. Cuando se acepte, la página estará en un par de minutos.

**Los perfiles son públicos.** Usa un apodo, no tu nombre y apellidos: el archivo dice por dónde te mueves.

## Encontrar tus datos

- Municipios, con el número de su provincia: <https://gasoil.thehashcode.org/municipios.json>
- Gasolineras de una provincia, con su `id`: `https://gasoil.thehashcode.org/gasolineras/<provincia>.json`
  (28 es Madrid, 15 es A Coruña).

Si hay dos municipios con el mismo nombre, añade la provincia: `"Sada, Navarra"`. Las gasolineras
pueden estar fuera de tus municipios.

## Con Claude

Pégale esto, cambiando lo que haga falta:

> En https://github.com/vps-didac/gasolina, lee perfiles/README.md y abre una PR con un perfil para mí.
> Apodo: … · Carburante: … · Municipios: … · Gasolineras: …

¿Quieres un widget para el móvil? Mira [WIDGET.md](../WIDGET.md).

Todo lo demás es igual para todas las páginas. Si quieres cambiar algo, copia el repositorio y hazlo a tu gusto.
