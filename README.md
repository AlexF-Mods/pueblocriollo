# Pueblo Criollo (`pueblocriollo`)

Fabric, Minecraft 26.3, Java 25. Pueblos colombianos, coloniales, cafeteros, costeros, del desierto y boyacenses, que se generan en el mundo. En multijugador instálalo en el servidor y en cada cliente.

## Qué trae

### Pueblo colonial

- **Plaza** con fuente, campana, árboles y tarima del picó, y a su alrededor **iglesia**, **tienda**, **fonda** y **taller**.
- **Calles** empedradas que siguen el terreno, con casas de cuatro colores, casas de tapia con teja vieja, casas de balcón y fincas cafeteras. Las ventanas tienen reja y macetas con flores.
- Aparece en llanuras, llanuras de girasoles, sabanas y praderas, lejos de las aldeas vanilla.

### Pueblo cafetero

- **Plaza** con jardines de colores, palmas de cera y un quiosco de guadua donde venden café. Alrededor, **iglesia** con torre, **café** de dos pisos, **cooperativa** con patio de secado y un **mirador** de guadua al que se puede subir.
- Casas de corredor, casas de balcón de dos colores y cafetales.
- **Calles** anchas para los vehículos: suben en rampas de un bloque, cruzan los barrancos con puentes de tablas y no les crecen árboles encima.
- Aparece en bosques, bosques de flores, de abedul y de cerezos, y en selva dispersa. Descarta los sitios muy inclinados, así que es menos común que el colonial.

### Pueblo costero

- **Plaza** con olas de arenisca, palmas de coco, sombrillas, quiosco de paja y picó con bafles. Alrededor, **faro** al que se puede subir, **mercado** de pescado, **restaurante** de playa, iglesia, tienda y taller.
- **Muelle** largo que entra al mar, con quiosco y dos botes en la punta. Cabe un vehículo.
- Casas de tabla pintada sobre pilotes, casas de balcón blanco y un **astillero** con una lancha a medio hacer.
- Aparece en playas, siempre con el muelle hacia el mar. Necesita agua honda al frente y tierra detrás, así que es poco común.

### Pueblo del desierto

Inspirado en las rancherías wayuu de La Guajira.

- **Plaza** con un tejido de rombos en el piso, una enramada grande con chinchorros y fogón, cardones, árboles de dividivi inclinados por el viento, puesto de mochilas y picó. Alrededor, **molino** de viento con jagüey, enramada de **tejedoras**, casa del **palabrero**, comedor, tienda y taller.
- Ranchos de barro y de yotojoro (la madera seca del cardón), cada uno con su enramada, y casas de techo plano como las del Cabo de la Vela.
- **Corrales** con chivos, charcas de **sal** y huertas de patilla cercadas con cactus.
- **Calles** de tierra anchas para los vehículos, con rampas y puentes.
- Aparece en desiertos de dunas suaves, así que es poco común.

### Pueblo boyacense

Pueblo de tierra fría, inspirado en Villa de Leyva y Ráquira.

- **Plaza** empedrada con pila de piedra, nogales, puesto de ruanas, puesto de comida y picó. Alrededor, **iglesia** de dos torres, **panadería** con horno de barro, **alfarería** de fachada de colores con su horno, **taller de ruanas** con ovejas, **molino** de agua, tienda y taller.
- Casonas blancas de balcón verde o de madera y casas de adobe con chimenea que echa humo.
- **Papales** cercados de piedra con espantapájaros, y **apriscos** con ovejas. El riego no se congela con el frío.
- **Cancha de tejo** con ramada, bancas, mesa de rana y un baúl con tejos, mechas y argollas, si está `juegoscriollos`.
- **Calles** empedradas anchas para los vehículos, con rampas y puentes.
- Aparece en taiga, llanuras nevadas, arboledas y colinas ventosas, donde el terreno sea parejo.

### En el camino

Lejos de los pueblos:

| Construcción | Qué tiene | Dónde |
|---|---|---|
| **Finca cafetera** | Casa con corredor, patio de secado, cafetal y dos aldeanos | Llanuras, praderas, bosques y selva dispersa |
| **Trapiche** | Molino de caña, hornilla con chimenea y cañaduzal | Llanuras, sabanas y selvas |
| **Capilla** | Espadaña con campana, bancas, altar y un cofre | Llanuras, praderas, sabana, bosques, taiga y colinas |
| **Parador** | Cocina, mesas, hamaca, el vendedor ambulante y mesa de rana si está `juegoscriollos` | Llanuras, sabanas, bosques y taiga |
| **Caserío** | Cuatro casas sobre pilotes, muelle con campana y tablero, y ocho aldeanos | Pantanos y manglares |
| **Ranchería** | Dos ranchos wayuu, enramada con fogón y vendedor ambulante, y corral de chivos | Desiertos |
| **Finca papera** | Dos casas de adobe con chimenea, papal con espantapájaros, aprisco y cuatro aldeanos | Taiga y llanuras nevadas |

Todo sale solo en **chunks nuevos**. Una pestaña de logros guía por cada lugar.

## Los aldeanos siguen igual

Cada pueblo es una aldea normal: camas, campana y puestos de trabajo. Los aldeanos son los de vanilla, con sus oficios, esmeraldas, reposición, crianza y gólem. Lo único que se suma a sus intercambios es el mapa de un pueblo; las aldeas vanilla no cambian. Hay edificio para los 13 oficios, aunque cada pueblo sale con una mezcla distinta.

El tendero, el vendedor ambulante, el mecánico, la panadera, la artesana y el pescador (este en el caserío) de `comerciocriollo` viven ahí **además** de los aldeanos y comercian en pesos.

## Mods

| Mod | Hace falta | Qué pone |
|---|---|---|
| `puebloyparamo` 2.2.0+ | Sí | Paredes, tejas, ventanas, balcones, puertas, macetas y faroles |
| `comerciocriollo` | No | Tendero, vendedor ambulante, mecánico, panadera, artesana, pescador y tablero de encargos |
| `gastronomia` 1.1.0+ | No | Olla de barro y café de las fincas |
| `homestead` | No | Sillas Rimax, mesas, cómodas, hamacas, mecedoras, lámparas, televisores, neveras y armarios |
| `juegoscriollos` | No | Cancha de tejo del pueblo boyacense, y mesa de rana ahí, en el café y en el parador |
| `musicacriolla` | No | Picó de la plaza |

Lo de un mod que falte queda vacío. Al generar un pueblo sin `comerciocriollo` el registro avisa `Skipping Entity`; no es un error.

## Encontrarlo

- **Cartógrafo** de nivel 2: algunos venden el mapa de un pueblo por 8 esmeraldas y una brújula.
- **Vendedor errante**: a veces lo trae, por 10 esmeraldas.

Funciona como los mapas de explorador de vanilla: marca un pueblo que aún no esté en otro mapa. Si no hay ninguno cerca, no lo ofrecen. El tendero de `comerciocriollo` vende otro, en pesos.

Con comandos:

```
/locate structure pueblocriollo:pueblo
/locate structure pueblocriollo:pueblo_cafetero
/locate structure pueblocriollo:pueblo_costero
/locate structure pueblocriollo:pueblo_desierto
/locate structure pueblocriollo:pueblo_boyacense
/locate structure pueblocriollo:finca_cafetera
/locate structure pueblocriollo:trapiche
/locate structure pueblocriollo:capilla
/locate structure pueblocriollo:parador
/locate structure pueblocriollo:caserio
/locate structure pueblocriollo:rancheria
/locate structure pueblocriollo:finca_papera
```

## Ajustes

No tiene archivo de configuración: todo se cambia con un datapack.

| Archivo | Qué controla |
|---|---|
| `data/pueblocriollo/worldgen/structure_set/pueblos.json` | Frecuencia: `spacing` 32 y `separation` 12, en chunks |
| `data/pueblocriollo/worldgen/structure_set/camino.json` | Lo mismo para las construcciones del camino: `spacing` 24 y `separation` 10, y el peso de cada una |
| `data/pueblocriollo/worldgen/structure/pueblo_cafetero.json` | Qué tan parejo debe ser el terreno, en bloques: `max_step` 7 cada 12 bloques, `max_rise` 16 desde la plaza y `max_street_step` 2 cada 4 bloques de calle. Con valores más altos sale más seguido, pero en laderas |
| `data/pueblocriollo/worldgen/structure/pueblo_costero.json` | `max_step` 6: desnivel máximo detrás de la plaza, en bloques, cada 8 bloques |
| `data/pueblocriollo/worldgen/structure/pueblo_desierto.json` y `pueblo_boyacense.json` | Los mismos límites del cafetero, más holgados: `max_step` 9, `max_rise` 20 y `max_street_step` 3 |
| `data/pueblocriollo/tags/block/calles.json` | Bloques que cuentan como calle para las rampas y los puentes de los pueblos cafetero, costero, del desierto y boyacense |
| `data/pueblocriollo/tags/worldgen/biome/has_structure/` | Biomas de cada una |
| `data/pueblocriollo/worldgen/template_pool/casas.json` | Qué casas salen en el pueblo colonial y con qué peso. Las de la plaza están en `casas_plaza.json` y las de los otros pueblos en `cafetero/`, `costero/`, `desierto/` y `boyacense/` |

## Desarrollo

Los edificios del pueblo colonial se escriben en `tools/build_town.py`, los del cafetero en `tools/coffee_town.py`, los del costero en `tools/port_town.py`, los del desierto en `tools/desert_town.py`, los del boyacense en `tools/highland_town.py` y los del camino en `tools/road_buildings.py`. El primero genera todos los `.nbt` y el worldgen. No edites esos archivos a mano.

```bash
python3 tools/build_town.py
./gradlew test
```

## Licencia

CC0-1.0.
