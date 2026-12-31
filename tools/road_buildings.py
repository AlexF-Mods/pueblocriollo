"""Construcciones sueltas en el camino, lejos de los pueblos: finca cafetera, trapiche, capilla, parador, caserío, ranchería y finca papera.

Lo llama build_town.py. Aquí y = 0 es el nivel del suelo: se entra sin escalón.
"""
from build_town import (BASE, BASES, DATA, FLOOR, FLOWERS, MOD, OLD_ROOF, P, POST, STONE, VILLAGERS, WALL, Piece, beam_with_lamp,
                        dump, planter, pool, shell)
from desert_town import MUD, SAND, SLATS, SMOOTH, cactus_garden, campfire, family_ranch, goat_pen, hammock, lamp_post, shade
from highland_town import farmhouse, potato_field, sheepfold
import highland_town

GUADUA, MAT, FENCE = P + "guadua", P + "esterilla_guadua", P + "cerca_guadua"
AIR, GRASS = "minecraft:air", "minecraft:grass_block"

# Nombre, peso y biomas de cada construcción
ROAD = {
    "finca_cafetera": (3, ["plains", "sunflower_plains", "meadow", "forest", "flower_forest", "birch_forest", "sparse_jungle"]),
    "trapiche": (3, ["plains", "savanna", "savanna_plateau", "sparse_jungle", "jungle", "bamboo_jungle"]),
    "capilla": (2, ["plains", "sunflower_plains", "meadow", "savanna", "forest", "birch_forest", "windswept_hills", "taiga"]),
    "parador": (3, ["plains", "sunflower_plains", "savanna", "savanna_plateau", "forest", "birch_forest", "taiga"]),
    "caserio": (3, ["swamp", "mangrove_swamp"]),
    "rancheria": (3, ["desert"]),
    "finca_papera": (3, ["snowy_plains", "snowy_taiga", "taiga", "old_growth_pine_taiga", "old_growth_spruce_taiga", "windswept_forest"]),
}

# Caserío: filas de pilotes bajo la superficie y altura del piso sobre el fondo de la pieza
PILES, DECK = 6, 8
# Ladera que se despeja alrededor si el caserío cae junto a una loma: ancho y alto, en bloques
BANK, BANK_HEIGHT = 8, 16
CLOCKWISE = {"north": "east", "east": "south", "south": "west", "west": "north"}


def grounds(name, size, **options):
    """Lote de pasto con el aire despejado encima."""
    p = Piece("camino/" + name, size, **options)
    w, h, d = size
    p.fill((0, w - 1), (0, 0), (0, d - 1), GRASS, snowy=False)
    p.fill((0, w - 1), (1, h - 1), (0, d - 1), AIR)
    return p


def shed(p, depth, material, eave=4):
    """Techo sobre postes, con los triángulos laterales cerrados y sin paredes."""
    w = p.size[0]
    p.gable_roof(eave, depth, (0, depth - 1))
    for x in (0, w - 1):
        for z in range(1, depth - 1):
            p.fill((x, x), (eave, eave - 1 + min(z, depth - 1 - z)), (z, z), material)


def coffee_farm():
    """Casa con corredor, patio donde se seca el café y cafetal con sombra. Viven dos aldeanos; uno es granjero."""
    p = grounds("finca_cafetera", (13, 10, 21), color="rojo")
    back = 9
    # Casa: el corredor ocupa z = 0..2 y las habitaciones z = 3..9
    p.fill((0, 12), (0, 0), (0, back), FLOOR)
    p.walls((0, 12), (1, 1), (3, back), P + BASES["rojo"])
    p.walls((0, 12), (2, 3), (3, back), WALL)
    p.gable_roof(4, 11, (3, back))
    p.fill((1, 11), (4, 6), (3, 3), WALL)
    p.fill((1, 11), (4, 4), (back, back), WALL)
    for x in (0, 12):
        for z in (3, back):
            p.fill((x, x), (1, 3), (z, z), POST, axis="y")
        # El costado del corredor queda abierto bajo el techo
        p.fill((x, x), (1, 3), (1, 2), AIR)
        p.set(x, 1, 1, P + "balcon_rojo")
        p.set(x, 1, 2, P + "balcon_rojo")
    for x in (0, 4, 8, 12):
        p.fill((x, x), (1, 3), (0, 0), POST, axis="y")
    for x in (1, 2, 3, 9, 10, 11):
        p.set(x, 1, 0, P + "balcon_rojo")
    p.door(6, 3)
    for x in (3, 9):
        p.window(x, 2, 3, "north")
        p.set(x, 1, 2, P + FLOWERS["rojo"], facing="north")
    for x, side in ((0, "west"), (12, "east")):
        p.window(x, 2, 6, side)
        p.window(x, 6, 6, side, open=False)
    for x in (4, 6, 8):
        p.window(x, 2, back, "south")
        p.set(x, 1, back + 1, P + FLOWERS["rojo"], facing="south")
    p.set(1, 1, 1, "homestead:mecedora", facing="north")
    p.set(10, 1, 1, "homestead:hamaca", facing="east", part="foot")
    p.set(11, 1, 1, "homestead:hamaca", facing="east", part="head")
    p.lamp(6, 3, 1, hanging=True)
    p.set(6, 4, 1, POST, axis="x")
    p.bed(1, 1, 7, "red")
    p.bed(11, 1, 7, "red")
    p.tall(3, 1, 8, "homestead:armario", "north")
    p.tall(9, 1, 8, "homestead:nevera", "north")
    p.chest(8, 1, 8, "north", "minecraft:chests/village/village_plains_house")
    p.set(1, 1, 4, "homestead:table")
    p.set(1, 2, 4, "homestead:lampara", facing="south", lit=True)
    p.set(2, 1, 4, "homestead:chair", facing="west")
    p.set(11, 1, 4, "homestead:drawer", facing="west")
    p.set(11, 2, 4, "homestead:televisor", facing="west", lit=False)
    beam_with_lamp(p, 4, 6)
    p.spawn(5, 0, 6, VILLAGERS, FLOOR)
    p.spawn(7, 0, 6, VILLAGERS, FLOOR)
    # Patio de secado: el café extendido son las alfombras
    p.fill((1, 11), (0, 0), (11, 12), STONE)
    p.fill((2, 6), (1, 1), (11, 12), "minecraft:brown_carpet")
    p.set(9, 1, 12, "minecraft:composter", level=0)
    p.set(10, 1, 12, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
    # Cafetal: una acequia al centro riega cuatro surcos por lado
    for z in range(14, 20):
        for x in (*range(2, 6), *range(7, 11)):
            p.set(x, 0, z, "minecraft:farmland", moisture=7)
            if x in (5, 7):
                p.set(x, 1, z, "minecraft:carrots", age=(x + z) % 8)
            else:
                p.set(x, 1, z, "gastronomia:coffee_crop", age=(x + 2 * z) % 4)
        p.set(6, 0, z, "minecraft:water", level=0)
    for x in range(13):
        p.set(x, 1, 20, FENCE)
    for z in range(13, 20):
        for x in (0, 12):
            p.set(x, 1, z, FENCE)
    for x in (0, 12):
        p.fill((x, x), (1, 1), (20, 20), GUADUA, axis="y")
        p.lamp(x, 2, 20)
    p.save()


def sugar_mill():
    """Trapiche: molino de tres mazas que mueve una vaca, hornilla con fondos de miel y cañaduzal con acequia."""
    p = grounds("trapiche", (13, 11, 15), roof=OLD_ROOF)
    p.fill((0, 12), (0, 0), (0, 8), "minecraft:coarse_dirt")
    p.fill((7, 12), (0, 0), (0, 8), STONE)
    shed(p, 9, MAT)
    for x in (0, 6, 12):
        for z in (0, 8):
            p.fill((x, x), (1, 3 if x != 6 or z != 0 else 3), (z, z), GUADUA, axis="y")
    p.fill((1, 11), (4, 4), (4, 4), GUADUA, axis="x")
    p.lamp(9, 3, 4, hanging=True)
    # Molino y la viga a la que se amarra el animal
    for x in (2, 3, 4):
        p.set(x, 1, 5, "minecraft:stripped_oak_log", axis="y")
    p.set(3, 2, 5, "minecraft:stripped_oak_log", axis="y")
    p.fill((3, 3), (3, 3), (2, 6), "minecraft:stripped_dark_oak_log", axis="z")
    p.set(3, 2, 2, "minecraft:dark_oak_fence")
    p.entity(4, 1, 2, "minecraft:cow")
    # Hornilla: tres fondos sobre ladrillo, la boca del horno y la chimenea
    p.fill((8, 11), (1, 1), (6, 6), "minecraft:bricks")
    for x in (8, 9, 10):
        p.set(x, 2, 6, "minecraft:water_cauldron", level=3)
    p.set(11, 1, 5, "minecraft:furnace", {"id": "minecraft:furnace"}, facing="north", lit=False)
    p.fill((11, 11), (1, 8), (6, 6), "minecraft:bricks")
    p.set(11, 9, 6, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    # Panela y bagazo
    p.chest(8, 1, 1, "south", "minecraft:chests/village/village_plains_house")
    p.set(9, 1, 1, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
    p.fill((1, 1), (1, 1), (6, 7), "minecraft:hay_block", axis="y")
    p.set(1, 2, 7, "minecraft:hay_block", axis="y")
    # Cañaduzal
    for z in (10, 11, 12, 13):
        for x in range(1, 12):
            if z == 12:
                p.set(x, 0, z, "minecraft:water", level=0)
            elif z != 10:
                p.fill((x, x), (1, 2 + (x * 7 + z) % 2), (z, z), "minecraft:sugar_cane", age=0)
    p.save()


def chapel():
    """Capilla de camino: espadaña con campana, dos filas de bancas y altar. No vive nadie."""
    p = shell("camino/capilla", 7, 11, wall_h=4, color="azul", extra=2)
    top = p.size[1] - 1
    for y in range(5, top):
        half = 3 if y < 8 else 2 if y < 10 else 1
        p.fill((3 - half, 3 + half), (y, y), (1, 1), WALL)
    p.fill((3, 3), (9, 10), (1, 1), AIR)
    p.set(3, 10, 1, "minecraft:bell", {"id": "minecraft:bell"}, attachment="ceiling", facing="north", powered=False)
    p.set(3, top, 1, "minecraft:dark_oak_fence", east=False, west=False, north=False, south=False, waterlogged=False)
    p.fill((3, 3), (4, 5), (1, 1), "minecraft:light_blue_stained_glass")
    p.set(3, 0, 0, STONE)
    for x in (0, 6):
        for z in (4, 6):
            p.fill((x, x), (2, 3), (z, z), "minecraft:light_blue_stained_glass")
    for z in (4, 6):
        for x in (1, 2, 4, 5):
            p.set(x, 1, z, "minecraft:dark_oak_stairs", facing="north", half="bottom", shape="straight", waterlogged=False)
    for x in (0, 6):
        planter(p, x, 0)
    p.fill((3, 3), (3, 4), (9, 9), "minecraft:light_blue_stained_glass")
    p.set(3, 1, 8, BASE)
    p.set(3, 2, 8, "minecraft:white_candle", candles=3, lit=True, waterlogged=False)
    for x in (2, 4):
        p.set(x, 1, 8, "minecraft:potted_white_tulip")
    p.chest(1, 1, 8, "north", "minecraft:chests/village/village_temple")
    p.fill((1, 5), (5, 5), (5, 5), POST, axis="x")
    p.lamp(3, 4, 5, hanging=True)
    p.save()


def roadside_inn():
    """Parador: comida a la orilla del camino, hamacas para descansar y el vendedor ambulante."""
    p = grounds("parador", (13, 10, 11), color="verde")
    p.fill((0, 12), (0, 0), (0, 8), STONE)
    shed(p, 9, MAT)
    for x in (0, 4, 8, 12):
        p.fill((x, x), (1, 3), (0, 0), GUADUA, axis="y")
    p.set(5, 3, 0, P + "letrero_fonda", facing="east")
    # Pared del fondo y cocina
    p.fill((0, 12), (1, 1), (7, 7), P + BASES["verde"])
    p.fill((0, 12), (2, 3), (7, 7), WALL)
    p.fill((1, 11), (4, 4), (7, 7), WALL)
    for x in (0, 12):
        p.fill((x, x), (1, 3), (7, 7), POST, axis="y")
    p.fill((1, 11), (4, 4), (4, 4), GUADUA, axis="x")
    for x in (3, 9):
        p.lamp(x, 3, 4, hanging=True)
    for x in (2, 10):
        p.window(x, 2, 7, "south")
        p.set(x, 1, 8, P + FLOWERS["verde"], facing="south")
    p.set(5, 1, 6, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    p.set(5, 2, 6, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)
    p.set(6, 1, 6, "minecraft:smoker", {"id": "minecraft:smoker"}, facing="north", lit=False)
    p.set(7, 1, 6, "homestead:drawer", facing="north")
    p.set(7, 2, 6, "homestead:televisor", facing="north", lit=True)
    p.tall(4, 1, 6, "homestead:nevera", "north")
    p.chest(8, 1, 6, "north", "minecraft:chests/village/village_plains_house")
    p.rana(11, 1, 6)
    # Baranda verde con paso al centro, mesas y hamaca
    for x in (1, 2, 3, 9, 10, 11):
        p.set(x, 1, 0, P + "balcon_verde")
    for x, color in ((2, "roja"), (6, "blanca")):
        p.set(x, 1, 3, "homestead:table")
        p.set(x - 1, 1, 3, "homestead:silla_rimax_" + color, facing="east")
        p.set(x + 1, 1, 3, "homestead:silla_rimax_" + color, facing="west")
    p.set(10, 1, 2, "homestead:hamaca", facing="east", part="foot")
    p.set(11, 1, 2, "homestead:hamaca", facing="east", part="head")
    p.entity(6, 1, 5, "comerciocriollo:vendedor_ambulante")
    # Atrás se amarran los animales
    for x in (1, 11):
        p.set(x, 1, 9, "minecraft:hay_block", axis="y")
    for x in range(3, 10):
        p.set(x, 1, 9, FENCE)
    p.save()


def stilt_house(color, wall, job):
    """Casa de 7x7 pintada, con techo de estera; la puerta mira al norte. Viven dos aldeanos."""
    p = shell("", 7, 7, color=color, wall=wall, roof=MAT)
    p.fill((0, 6), (0, 0), (0, 0), FLOOR)
    p.fill((0, 6), (0, 0), (6, 6), FLOOR)
    for x, side in ((0, "west"), (6, "east")):
        p.window(x, 2, 3, side)
    p.window(3, 2, 5, "south")
    p.bed(1, 1, 3, "white")
    p.bed(5, 1, 3, "white")
    p.set(1, 1, 2, "homestead:table")
    p.set(1, 2, 2, "homestead:lampara", facing="south", lit=True)
    block, props, nbt = job
    p.set(5, 1, 2, block, nbt, **props)
    p.lamp(3, 3, 3, hanging=True)
    p.set(3, 4, 3, POST, axis="x")
    p.spawn(2, 0, 3, VILLAGERS, FLOOR)
    p.spawn(4, 0, 3, VILLAGERS, FLOOR)
    return p


def attach(target, piece, x0, y0, z0, turns):
    """Copia una pieza cuadrada dentro de otra, girada {@code turns} cuartos a la derecha."""
    last = piece.size[0] - 1
    for (x, y, z), (block, props, nbt) in piece.cells.items():
        props = dict(props)
        for _ in range(turns):
            x, z = last - z, x
            if props.get("facing") in CLOCKWISE:
                props["facing"] = CLOCKWISE[props["facing"]]
            if props.get("axis") in ("x", "z"):
                props["axis"] = "z" if props["axis"] == "x" else "x"
        target.set(x0 + x, y0 + y, z0 + z, block, nbt, **props)


def stilt_hamlet():
    """Caserío sobre pilotes: cuatro casas alrededor de un muelle con campana. Solo ocupa lo que pisa; no rellena el agua."""
    p = Piece("", (27, DECK + 9, 27), "verde")
    houses = [  # Casa, esquina y giro para que la puerta mire al muelle
        (stilt_house("azul", "minecraft:warped_planks", ("minecraft:barrel", {"facing": "up", "open": False}, {"id": "minecraft:barrel"})), 10, 0, 2),
        (stilt_house("rojo", "minecraft:cherry_planks", ("minecraft:loom", {"facing": "west"}, None)), 20, 10, 3),
        (stilt_house("amarillo", "minecraft:bamboo_planks", ("minecraft:smoker", {"facing": "west", "lit": False}, {"id": "minecraft:smoker"})), 10, 20, 0),
        (stilt_house("verde", "minecraft:mangrove_planks", ("minecraft:cauldron", {}, None)), 0, 10, 1),
    ]
    # Muelle de 9x9 y pasarelas de 3 de ancho hasta cada porche
    decks = [((9, 17), (9, 17)), ((12, 14), (7, 8)), ((12, 14), (18, 19)), ((7, 8), (12, 14)), ((18, 19), (12, 14))]
    for xs, zs in decks:
        p.fill(xs, (DECK, DECK), zs, FLOOR)
        p.fill(xs, (DECK + 1, DECK + 4), zs, AIR)
    for house, x, z, turns in houses:
        p.fill((x, x + 6), (DECK + 1, DECK + 6), (z, z + 6), AIR)
        attach(p, house, x, DECK, z, turns)
        for dx in (0, 6):
            for dz in (0, 6):
                p.fill((x + dx, x + dx), (0, DECK - 1), (z + dz, z + dz), GUADUA, axis="y")
    for x in (9, 13, 17):
        for z in (9, 13, 17):
            p.fill((x, x), (0, DECK - 1), (z, z), GUADUA, axis="y")
    # Baranda con paso hacia las casas y dos escaleras al agua
    y = DECK + 1
    steps = "minecraft:spruce_stairs"
    for i in range(9, 18):
        if not 12 <= i <= 14:
            for x, z in ((i, 9), (i, 17), (9, i), (17, i)):
                p.set(x, y, z, FENCE)
    for x, z, facing, out in ((9, 17, "east", -1), (17, 9, "west", 1)):
        p.set(x, y, z, AIR)
        for step in (1, 2):
            p.set(x + out * step, DECK - step + 1, z, steps, facing=facing, half="bottom", shape="straight", waterlogged=False)
            p.fill((x + out * step, x + out * step), (DECK - step + 2, DECK + 3), (z, z), AIR)
    for x, z in ((9, 9), (17, 17)):
        p.set(x, y, z, GUADUA, axis="y")
        p.lamp(x, y + 1, z)
    # Muelle: campana, tablero, fogón y mesa
    p.set(13, y, 13, P + BASES["verde"])
    p.set(13, y + 1, 13, "minecraft:bell", {"id": "minecraft:bell"}, attachment="floor", facing="north", powered=False)
    p.set(16, y, 16, P + BASES["verde"])
    p.set(16, y + 1, 16, "comerciocriollo:tablero_encargos", {"id": "comerciocriollo:tablero_encargos"}, facing="north")
    p.set(10, y, 10, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="south", lit=True, signal_fire=False, waterlogged=False)
    p.set(10, y + 1, 10, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="south", lit=False)
    p.chest(16, y, 10, "south", "minecraft:chests/village/village_fisher")
    p.set(10, y, 15, "homestead:table")
    p.set(11, y, 15, "homestead:silla_rimax_azul", facing="west")
    p.set(10, y, 14, "homestead:silla_rimax_blanca", facing="south")
    p.spawn(15, DECK, 12, "minecraft:village/common/cats", FLOOR)
    # El despeje se abre un bloque por cada bloque de altura; en un pantano plano solo hay aire y no cambia nada
    low, side = PILES + 1, 27 + 2 * BANK
    whole = Piece("camino/caserio", (side, low + BANK_HEIGHT, side))
    for y in range(low, low + BANK_HEIGHT):
        edge = max(0, BANK - (y - low))
        whole.fill((edge, side - 1 - edge), (y, y), (edge, side - 1 - edge), AIR)
    attach(whole, p, BANK, 0, BANK, 0)
    whole.entity(BANK + 11, DECK + 1, BANK + 11, "comerciocriollo:pescador")
    whole.save()


def stamp(p, part, dx, dz, step=SMOOTH, people=True):
    """Copia una pieza de un pueblo dentro de otra. La unión con la calle queda como el piso `step`, o como su portillo."""
    for (x, y, z), (block, props, nbt) in part.cells.items():
        if nbt and nbt.get("name") == MOD + "entrada":
            final, _, state = nbt["final_state"].partition("[")
            props = dict(pair.split("=") for pair in state.rstrip("]").split(",")) if state else {}
            p.set(x + dx, y, z + dz, final if y else step, **(props if y else {}))
        elif not people and nbt and nbt.get("pool", "").endswith("/villagers"):
            p.set(x + dx, y, z + dz, nbt["final_state"])
        else:
            p.cells[x + dx, y, z + dz] = (block, dict(props), nbt)
    for e in part.entities:
        x, y, z = e["blockPos"]
        p.entity(x + dx, y, z + dz, e["nbt"]["id"])


def rancheria():
    """Ranchería wayuu: dos ranchos de una familia, enramada común con fogón y quien vende, y corral de chivos."""
    p = Piece("camino/rancheria", (23, 11, 28))
    p.fill((0, 22), (0, 0), (0, 27), SAND)
    p.fill((0, 22), (1, 10), (0, 27), AIR)
    stamp(p, goat_pen(), 0, 0)
    stamp(p, family_ranch("pastor", "rojo", MUD, False), 0, 14)
    stamp(p, family_ranch("talabartero", "azul", SLATS, True), 14, 14)
    # Enramada común
    p.fill((13, 21), (0, 0), (2, 8), SMOOTH)
    shade(p, (13, 21), (2, 8), 3, [(x, z) for x in (13, 21) for z in (2, 8)])
    p.fill((17, 17), (3, 3), (3, 7), "minecraft:stripped_spruce_log", axis="z")
    p.lamp(17, 2, 5, hanging=True)
    hammock(p, 14, 1, 3)
    hammock(p, 19, 1, 3)
    campfire(p, 17, 1, 7)
    for x, facing in ((15, "west"), (19, "east")):
        p.set(x, 1, 7, "minecraft:spruce_stairs", facing=facing, half="bottom", shape="straight", waterlogged=False)
    p.entity(17, 1, 4, "comerciocriollo:vendedor_ambulante", Variant=0)
    cactus_garden(p, 11, 17, 4)
    lamp_post(p, 11, 13)
    lamp_post(p, 22, 11)
    p.save()


def potato_farm():
    """Finca papera de tierra fría: dos casas de adobe con chimenea, papal y aprisco. Viven cuatro aldeanos."""
    p = grounds("finca_papera", (23, 12, 25))
    stamp(p, sheepfold(), 0, 0)
    stamp(p, potato_field(), 12, 0, people=False)
    stamp(p, farmhouse("pastor", "verde", OLD_ROOF), 1, 15, "minecraft:stone_bricks")
    stamp(p, farmhouse("granjero", "azul", MAT), 13, 15, "minecraft:stone_bricks")
    p.fill((11, 11), (0, 0), (0, 14), "minecraft:gravel")
    p.fill((5, 17), (0, 0), (13, 14), "minecraft:gravel")
    highland_town.lamp_post(p, 11, 17)
    p.save()


def build():
    coffee_farm()
    stilt_hamlet()
    rancheria()
    potato_farm()
    sugar_mill()
    chapel()
    roadside_inn()
    for name, (_, biomes) in ROAD.items():
        pool("camino/" + name, [("camino/" + name, 1)])
        dump(DATA / f"worldgen/structure/{name}.json", {
            "type": "minecraft:jigsaw", "biomes": f"#{MOD}has_structure/{name}", "step": "surface_structures",
            "terrain_adaptation": "none" if name == "caserio" else "beard_thin", "spawn_overrides": {}, "start_pool": MOD + "camino/" + name, "size": 1,
            "start_height": {"absolute": -PILES if name == "caserio" else 0}, "project_start_to_heightmap": "WORLD_SURFACE_WG",
            "max_distance_from_center": 80, "use_expansion_hack": False})
        dump(DATA / f"tags/worldgen/biome/has_structure/{name}.json", {"values": ["minecraft:" + b for b in biomes]})
    dump(DATA / "worldgen/structure_set/camino.json", {
        "placement": {"type": "minecraft:random_spread", "salt": 1810202612, "spacing": 24, "separation": 10,
                      "exclusion_zone": {"other_set": MOD + "pueblos", "chunk_count": 8}},
        "structures": [{"structure": MOD + name, "weight": weight} for name, (weight, _) in ROAD.items()]})
