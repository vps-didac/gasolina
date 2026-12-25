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

# Opcional. Marca Club Carrefour en todas sus gasolineras: sale el precio con el descuento en verde.
clubes = ["carrefour"]
```

## Club Carrefour

Todas las gasolineras Carrefour enseñan un aviso en naranja con el precio si tienes el club, aunque tu perfil no
lo diga. Quien lo tiene lo marca en el botón **%** de cualquier Carrefour, o en el editor. Con `clubes = ["carrefour"]`
sale ya marcado en tu página, para que lo vea quien no vaya a tocar nada.

El porcentaje está en `CLUBES` de `web/public/app.js`. Carrefour lo devuelve como cheque, no en el surtidor,
así que la web enseña el precio con el descuento aparte del precio oficial.

## Lo más fácil

Al pie de la web, **Hazte la tuya** o **Editar esta página**. En la ventana eliges carburante, idioma, municipios,
gasolineras y clubes; las gasolineras se buscan por marca, calle o municipio, en toda la provincia, y su número se
pone solo. Al terminar hay tres salidas:

- **Copiar para mi agente:** el texto completo, para pegarlo en Claude u otro agente.
- **Editar en GitHub:** si la página es nueva, se abre GitHub con el archivo ya escrito. Si ya existe, el texto va
  copiado y hay que pegarlo sobre el archivo.
- **Enviar:** manda el texto por la app que uses. Solo sale en navegadores que permiten compartir.

Nada de esto guarda datos en el servidor: los cambios siguen llegando como PR.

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
