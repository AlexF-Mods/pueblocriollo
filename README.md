# Pueblo Criollo (`pueblocriollo`)

Fabric, Minecraft 26.3, Java 25. Pueblos coloniales colombianos que se generan en el mundo. En multijugador basta con que los demás mods del pack estén en cliente y servidor; este solo aporta datos.

## Qué trae

- **Plaza** con fuente, campana, árboles y tarima del picó, y a su alrededor **iglesia**, **tienda**, **fonda** y **taller**.
- **Calles** empedradas que siguen el terreno, con casas de cuatro colores, casas de tapia con teja vieja, casas de balcón y fincas cafeteras. Las ventanas tienen reja y macetas con flores.
- Aparece en llanuras, llanuras de girasoles, sabanas y praderas, lejos de las aldeas vanilla.

Y en el camino, lejos de los pueblos:

| Construcción | Qué tiene | Dónde |
|---|---|---|
| **Finca cafetera** | Casa con corredor, patio de secado, cafetal y dos aldeanos | Llanuras, praderas, bosques y selva dispersa |
| **Trapiche** | Molino de caña, hornilla con chimenea y cañaduzal | Llanuras, sabanas y selvas |
| **Capilla** | Espadaña con campana, bancas, altar y un cofre | Llanuras, praderas, sabana, bosques, taiga y colinas |
| **Parador** | Cocina, mesas, hamaca y el vendedor ambulante | Llanuras, sabanas, bosques y taiga |
| **Caserío** | Cuatro casas sobre pilotes, muelle con campana y tablero, y ocho aldeanos | Pantanos y manglares |

Todo sale solo en **chunks nuevos**. Una pestaña de logros guía por cada lugar.

## Los aldeanos siguen igual

El pueblo es una aldea normal: camas, campana y puestos de trabajo. Los aldeanos son los de vanilla, con sus oficios, esmeraldas, reposición, crianza y gólem. El mod no cambia sus intercambios ni las aldeas vanilla. Hay edificio para los 13 oficios, aunque cada pueblo sale con una mezcla distinta.

El tendero, el vendedor ambulante, el mecánico, la panadera, la artesana y el pescador (este en el caserío) de `comerciocriollo` viven ahí **además** de los aldeanos y comercian en pesos.

## Mods

| Mod | Hace falta | Qué pone |
|---|---|---|
| `puebloyparamo` 2.1.0+ | Sí | Paredes, tejas, ventanas, balcones, puertas, macetas y faroles |
| `comerciocriollo` | No | Tendero, vendedor ambulante, mecánico, panadera, artesana, pescador y tablero de encargos |
| `gastronomia` 1.1.0+ | No | Olla de barro y café de las fincas |
| `homestead` | No | Sillas Rimax, mesas, cómodas, hamacas, mecedoras, lámparas, televisores, neveras y armarios |
| `musicacriolla` | No | Picó de la plaza |

Lo de un mod que falte queda vacío. Al generar un pueblo sin `comerciocriollo` el registro avisa `Skipping Entity`; no es un error.

## Encontrarlo

```
/locate structure pueblocriollo:pueblo
/locate structure pueblocriollo:finca_cafetera
/locate structure pueblocriollo:trapiche
/locate structure pueblocriollo:capilla
/locate structure pueblocriollo:parador
/locate structure pueblocriollo:caserio
```

## Ajustes

No tiene archivo de configuración: todo se cambia con un datapack.

| Archivo | Qué controla |
|---|---|
| `data/pueblocriollo/worldgen/structure_set/pueblos.json` | Frecuencia: `spacing` 32 y `separation` 12, en chunks |
| `data/pueblocriollo/worldgen/structure_set/camino.json` | Lo mismo para las construcciones del camino: `spacing` 24 y `separation` 10, y el peso de cada una |
| `data/pueblocriollo/tags/worldgen/biome/has_structure/` | Biomas de cada una |
| `data/pueblocriollo/worldgen/template_pool/casas.json` | Qué casas salen y con qué peso |

## Desarrollo

Los edificios del pueblo se escriben en `tools/build_town.py` y los del camino en `tools/road_buildings.py`. El primero genera todos los `.nbt` y el worldgen. No edites esos archivos a mano.

```bash
python3 tools/build_town.py
./gradlew test
```

## Licencia

CC0-1.0.
