# Pueblo Criollo (`pueblocriollo`)

Fabric, Minecraft 26.3, Java 25. Pueblos coloniales colombianos que se generan en el mundo. En multijugador basta con que los demás mods del pack estén en cliente y servidor; este solo aporta datos.

## Qué trae

- **Plaza** con fuente, campana, árboles y tarima del picó, y a su alrededor **iglesia**, **tienda**, **fonda** y **taller**.
- **Calles** empedradas que siguen el terreno, con casas de zócalo azul, casas de balcón y fincas cafeteras.
- Aparece en llanuras, llanuras de girasoles, sabanas y praderas, lejos de las aldeas vanilla. Solo en **chunks nuevos**.

## Los aldeanos siguen igual

El pueblo es una aldea normal: camas, campana y puestos de trabajo. Los aldeanos son los de vanilla, con sus oficios, esmeraldas, reposición, crianza y gólem. El mod no cambia sus intercambios ni las aldeas vanilla. Hay edificio para los 13 oficios, aunque cada pueblo sale con una mezcla distinta.

El tendero, el vendedor ambulante y el mecánico de `comerciocriollo` viven ahí **además** de los aldeanos y comercian en pesos.

## Mods

| Mod | Hace falta | Qué pone |
|---|---|---|
| `puebloyparamo` 2.0.0+ | Sí | Paredes, tejas, balcones, puertas y faroles |
| `comerciocriollo` | No | Tendero, vendedor ambulante, mecánico y tablero de encargos |
| `gastronomia` 1.1.0+ | No | Olla de barro y café de las fincas |
| `homestead` | No | Sillas Rimax, mesas, cómodas y hamacas |
| `musicacriolla` | No | Picó de la plaza |

Lo de un mod que falte queda vacío. Al generar un pueblo sin `comerciocriollo` el registro avisa `Skipping Entity`; no es un error.

## Encontrarlo

```
/locate structure pueblocriollo:pueblo
```

## Ajustes

No tiene archivo de configuración: todo se cambia con un datapack.

| Archivo | Qué controla |
|---|---|
| `data/pueblocriollo/worldgen/structure_set/pueblos.json` | Frecuencia: `spacing` 32 y `separation` 12, en chunks |
| `data/pueblocriollo/tags/worldgen/biome/has_structure/pueblo.json` | Biomas |
| `data/pueblocriollo/worldgen/template_pool/casas.json` | Qué casas salen y con qué peso |

## Desarrollo

Los edificios se escriben en `tools/build_town.py`, que genera los `.nbt` y el worldgen. No edites esos archivos a mano.

```bash
python3 tools/build_town.py
./gradlew test
```

## Licencia

CC0-1.0.
