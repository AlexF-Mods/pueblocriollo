"""Pueblo costero de las playas: plaza con quiosco de paja y picó, muelle, faro, plaza de mercado, restaurante, astillero
y casas de tabla pintada.

Lo llama build_town.py. Las piezas quedan en structure/costero; la iglesia, la tienda, el taller y las casas de oficio son
las del pueblo colonial. El norte de la plaza es el lado del mar: PortStructure gira el pueblo para que así sea.
"""
import math

from build_town import (BASE, DATA, FLOWERS, JOBS, MOD, P, POST, STEP, STONE, VILLAGERS, WALL, COLORS, Piece, balcony_house,
                        beam_with_lamp, dump, pool, stairs_of, stall)
from coffee_town import (AIR, FENCE, GUADUA, MAT, STAIR, STAIR_JSON, kiosk, lamp_post, palm_crown, pyramid, streets)

SAND, SMOOTH = "minecraft:sand", "minecraft:smooth_sandstone"
# Tabla, pilote y baranda del muelle. La tabla está en la etiqueta «calles»; los pilotes los alarga TownStreets
DECK, PILE, RAIL = "minecraft:dark_oak_planks", "minecraft:stripped_spruce_log", "minecraft:spruce_fence"
PORCH, WHITE_POST = "minecraft:birch_planks", "minecraft:stripped_birch_log"
ZINC, THATCH = "minecraft:mangrove_planks", MAT
# Tabla pintada de cada color de casa
BOARDS = {"azul": "minecraft:warped_planks", "rojo": "minecraft:cherry_planks", "amarillo": "minecraft:bamboo_planks",
          "verde": "minecraft:waxed_oxidized_cut_copper"}


def coconut_palm(p, x, z, y, height, lean):
    """Palma de coco inclinada por el viento, con cocos bajo el penacho. lean = (dx, dz), un bloque hacia un lado."""
    half = height // 2
    p.fill((x, x), (y, y + half), (z, z), "minecraft:jungle_log", axis="y")
    x, z = x + lean[0], z + lean[1]
    p.fill((x, x), (y + half, y + height - 1), (z, z), "minecraft:jungle_log", axis="y")
    palm_crown(p, x, y + height, z)
    for dx, dz, facing in ((1, 0, "west"), (0, -1, "south")):
        p.set(x + dx, y + height - 1, z + dz, "minecraft:cocoa", age=2, facing=facing)


def parasol(p, x, z, color):
    """Mesa con sombrilla de playa y dos sillas."""
    p.fill((x, x), (1, 3), (z, z), RAIL)
    p.fill((x - 1, x + 1), (4, 4), (z - 1, z + 1), f"minecraft:{color}_carpet")
    p.set(x, 4, z, f"minecraft:{color}_wool")
    p.set(x - 1, 1, z, "homestead:silla_rimax_azul", facing="east")
    p.set(x + 1, 1, z, "homestead:silla_rimax_blanca", facing="west")


def plaza():
    n, c, lot = 33, 16, 6
    p = Piece("costero/plaza", (n, 15, n))
    p.fill((0, n - 1), (1, 14), (0, n - 1), AIR)
    p.fill((0, n - 1), (0, 0), (0, n - 1), STONE)
    # Malecón: olas de arenisca. El borde y las vías quedan en adoquín para que las calles empalmen
    for x in range(4, n - 4):
        for z in range(4, n - 4):
            if (z + round(1.6 * math.sin(x * math.pi / 4))) % 4 < 2:
                p.set(x, 0, z, SMOOTH)
    kiosk(p, c, THATCH)
    # Mostrador de frutas
    for dx in (-1, 0, 1):
        p.set(c + dx, 1, c + 2, "minecraft:stripped_oak_log", axis="y")
    p.set(c - 1, 2, c + 2, "minecraft:melon")
    p.set(c + 1, 2, c + 2, P + "maceta_novios")
    p.entity(c, 2, c + 1, "comerciocriollo:vendedor_ambulante", Variant=0)
    # Arenales con palmas en las cuatro esquinas, y sombrillas al lado
    for x, z, height, lean, color, shade in ((9, 9, 8, (-1, 0), "azul", "light_blue"), (23, 9, 9, (1, 0), "rojo", "red"),
                                             (23, 23, 8, (0, 1), "amarillo", "yellow"), (9, 23, 9, (0, 1), "verde", "lime")):
        p.walls((x - 2, x + 2), (0, 0), (z - 2, z + 2), STONE)
        p.fill((x - 1, x + 1), (0, 0), (z - 1, z + 1), SAND)
        p.walls((x - 2, x + 2), (1, 1), (z - 2, z + 2), P + "adoquin_colonial_slab")
        coconut_palm(p, x, z, 1, height, lean)
        p.set(x + 1, 1, z + 1, "minecraft:dead_bush")
        parasol(p, x, z + (-5 if z < c else 5), shade)
        lamp_post(p, 1 if x < c else n - 2, 1 if z < c else n - 2, color)
    # Campana y tablero de encargos
    p.set(c, 1, c - 6, BASE)
    p.set(c, 2, c - 6, "minecraft:bell", {"id": "minecraft:bell"}, attachment="floor", facing="north", powered=False)
    p.set(c, 1, c + 6, BASE)
    p.set(c, 2, c + 6, "comerciocriollo:tablero_encargos", {"id": "comerciocriollo:tablero_encargos"}, facing="south")
    stall(p, c + 6, c - 2, "west", ("cyan", "white"), "letrero_sombreros",
          ((P + "maceta_novios", {}), ("minecraft:orange_carpet", {})),
          (("minecraft:magenta_wool", {}), ("minecraft:cyan_wool", {})), "comerciocriollo:artesana")
    # Picó con bafles y luces, y el espacio para bailar al frente
    x, music = c - 8, "musicacriolla:"
    for z in (c - 1, c + 1):
        p.set(x, 1, z, music + "bafle_medios", facing="east", playing=False)
        p.set(x, 2, z, music + "bafle_medios", facing="east", playing=False)
    p.set(x, 1, c, STONE)
    p.set(x, 2, c, music + "pico", {"id": music + "pico"}, facing="east", playing=False)
    p.set(x, 3, c, music + "luces_pico", facing="east", playing=False)
    p.spawn(c, 0, 6, VILLAGERS, STONE)
    p.spawn(3, 0, c + 4, "minecraft:village/common/iron_golem", STONE)
    p.spawn(c, 0, n - 6, "minecraft:village/common/cats", STONE)
    lots = {("north", lot): "costero/faro", ("north", n - 1 - lot): "costero/mercado", ("south", lot): "iglesia",
            ("south", n - 1 - lot): "costero/restaurante", ("east", lot): "taller", ("west", n - 1 - lot): "tienda"}
    for side in ("north", "south", "west", "east"):
        for at in (lot, c, n - 1 - lot):
            x, z = {"north": (at, 0), "south": (at, n - 1), "west": (0, at), "east": (n - 1, at)}[side]
            if at != c:
                p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", MOD + lots.get((side, at), "costero/casas"))
            elif side == "north":
                p.jigsaw(x, 1, z, side, MOD + "muelle", MOD + "muelle", MOD + "costero/bajada")
            else:
                p.jigsaw(x, 1, z, side, MOD + "calle_ancha", MOD + "calle_ancha", MOD + "costero/salidas")
    p.save()


def lighthouse():
    """Faro a rayas rojas y blancas. Se sube por dentro hasta el balcón."""
    p = Piece("costero/faro", (9, 29, 9), "rojo")
    c, deck = 4, 19
    p.fill((0, 8), (0, 0), (0, 8), STONE)
    p.fill((0, 8), (1, 28), (0, 8), AIR)
    for y in range(1, deck):
        p.walls((2, 6), (y, y), (2, 6), WALL if (y - 1) // 3 % 2 else "minecraft:red_concrete")
    # Balcón y cuarto de la luz
    p.fill((1, 7), (deck, deck), (1, 7), STONE)
    p.walls((1, 7), (deck + 1, deck + 1), (1, 7), P + "balcon_blanco")
    p.walls((2, 6), (deck + 1, deck + 3), (2, 6), "minecraft:glass_pane")
    for x in (2, 6):
        for z in (2, 6):
            p.fill((x, x), (deck + 1, deck + 3), (z, z), "minecraft:red_concrete")
    p.fill((c, c), (deck + 1, deck + 2), (2, 2), AIR)
    p.set(c, deck + 1, c, BASE)
    p.set(c, deck + 2, c, "minecraft:ochre_froglight", axis="y")
    p.set(c, deck + 3, c, "minecraft:ochre_froglight", axis="y")
    p.fill((1, 7), (deck + 4, deck + 4), (1, 7), WALL)
    pyramid(p, c, c, deck + 5, 3, ZINC)
    p.fill((c, c), (1, deck), (5, 5), "minecraft:ladder", facing="north", waterlogged=False)
    p.door(c, 2)
    for y in (6, 12):
        p.window(c, y, 2, "north")
        p.window(2, y + 3, c, "west")
        p.window(6, y + 3, c, "east")
    p.set(3, 1, 3, "minecraft:cartography_table")
    p.chest(5, 1, 3, "west", "minecraft:chests/village/village_cartographer")
    p.lamp(5, 2, 3)
    for x in (0, 8):
        for z in (0, 8):
            p.set(x, 1, z, BASE)
            p.lamp(x, 2, z)
    p.entrance(c, 0, STEP + STAIR_JSON)
    p.save()


def fish_market():
    """Plaza de mercado abierta bajo techo de paja: mesones con hielo, barriles y tinas de agua."""
    p = Piece("costero/mercado", (13, 11, 11), "azul", MAT, THATCH)
    p.fill((0, 12), (0, 0), (0, 10), STONE)
    p.fill((0, 12), (1, 4), (0, 10), AIR)
    p.gable_roof(4, 11, (0, 10))
    for x in (0, 12):
        for z in range(1, 10):
            p.fill((x, x), (4, 3 + min(z, 10 - z)), (z, z), MAT)
    for x in (0, 4, 8, 12):
        for z in (0, 10):
            p.fill((x, x), (1, 3), (z, z), GUADUA, axis="y")
        p.fill((x, x), (4, 4), (1, 9), GUADUA, axis="z")
    for z in (4, 7):
        for x0 in (1, 8):
            for x in range(x0, x0 + 4):
                p.set(x, 1, z, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
                if (x + z) % 2:
                    p.set(x, 2, z, "minecraft:white_carpet")
    for x, block in ((2, "minecraft:tube_coral_block"), (10, "minecraft:dried_kelp_block")):
        p.set(x, 1, 9, "minecraft:packed_ice")
        p.set(x + 1, 1, 9, "minecraft:water_cauldron", level=3)
        p.set(x - 1, 1, 9, block)
    p.set(5, 3, 0, P + "letrero_fonda", facing="north")
    for x in (2, 6, 10):
        p.lamp(x, 3, 0 if x == 6 else 2, hanging=True)
        if x != 6:
            p.fill((x - 1, x + 1), (4, 4), (2, 2), GUADUA, axis="x")
    p.entity(6, 1, 6, "comerciocriollo:pescador")
    p.spawn(6, 0, 3, VILLAGERS, STONE)
    p.entrance(6, 0, STEP + STAIR_JSON)
    p.save()


def restaurant():
    """Restaurante de playa: terraza con mesas bajo la paja, cocina atrás y cama para quien lo atiende."""
    p = Piece("costero/restaurante", (11, 12, 13), "azul", BOARDS["azul"], THATCH)
    back = 11
    p.fill((0, 10), (0, 0), (0, back), PORCH)
    p.fill((0, 10), (1, 4), (0, 12), AIR)
    p.walls((0, 10), (1, 4), (7, back), BOARDS["azul"])
    p.fill((1, 9), (1, 4), (8, back - 1), AIR)
    p.gable_roof(4, 13, (7, back))
    for z in range(1, 7):
        for x in (0, 10):
            p.fill((x, x), (4, 3 + z), (z, z), MAT)
    p.fill((1, 9), (4, 9), (7, 7), BOARDS["azul"])
    for x in (0, 10):
        p.fill((x, x), (1, 3), (0, 0), GUADUA, axis="y")
    for x in (0, 10):
        p.fill((x, x), (1, 3), (4, 4), GUADUA, axis="y")
        for z in (1, 2, 3, 5, 6):
            p.set(x, 1, z, P + "balcon_blanco")
    for x in (1, 2, 8, 9):
        p.set(x, 1, 0, P + "balcon_blanco")
    # Ventana de servicio con barra
    p.fill((2, 6), (2, 3), (7, 7), AIR)
    p.fill((2, 6), (2, 2), (7, 7), "minecraft:birch_slab", type="bottom", waterlogged=False)
    p.set(3, 2, 7, "minecraft:cake", bites=0)
    p.door(8, 7)
    p.set(8, 3, 6, P + "letrero_fonda", facing="north")
    for x, z, color in ((2, 2, "roja"), (8, 2, "azul"), (2, 5, "blanca")):
        p.set(x, 1, z, "homestead:table_birch")
        p.set(x - 1, 1, z, "homestead:silla_rimax_" + color, facing="east")
        p.set(x + 1, 1, z, "homestead:silla_rimax_" + color, facing="west")
    p.fill((1, 9), (4, 4), (3, 3), GUADUA, axis="x")
    for x in (3, 7):
        p.lamp(x, 3, 3, hanging=True)
    p.set(2, 1, 10, "minecraft:smoker", {"id": "minecraft:smoker"}, facing="north", lit=False)
    p.set(4, 1, 10, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    p.set(4, 2, 10, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)
    p.set(5, 1, 10, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="north", open=False)
    p.tall(6, 1, 10, "homestead:nevera", "north")
    p.lamp(1, 1, 8)
    p.bed(9, 1, 9, "light_blue")
    p.window(10, 2, 9, "east")
    p.spawn(6, 0, 9, VILLAGERS, PORCH)
    p.entrance(5, 0, STEP + STAIR_JSON)
    p.save()


def shore_house(color, roof, job):
    """Casa isleña sobre pilotes cortos: tabla pintada, porche blanco con hamaca y techo de paja o de zinc rojo."""
    wall = BOARDS[color]
    p = Piece("costero/isla_" + color, (9, 12, 12), color, wall, roof)
    front, back = 4, 10
    p.fill((0, 8), (0, 10), (0, 11), AIR)
    for x in (0, 4, 8):
        for z in (2, 6, back):
            p.set(x, 0, z, WHITE_POST, axis="y")
    p.fill((0, 8), (1, 1), (2, back), PORCH)
    p.walls((0, 8), (2, 4), (front, back), wall)
    p.gable_roof(5, 12, (front, back))
    p.fill((1, 7), (5, 7), (front, front), wall)
    p.fill((1, 7), (5, 5), (back, back), wall)
    for x in (0, 8):
        for z in (front, back):
            p.fill((x, x), (2, 4), (z, z), WHITE_POST, axis="y")
        p.fill((x, x), (2, 4), (2, 2), WHITE_POST, axis="y")
        p.set(x, 2, 3, P + "balcon_blanco")
        p.window(x, 3, 7, "west" if x == 0 else "east")
    for x in (1, 2, 6, 7):
        p.set(x, 2, 2, P + "balcon_blanco")
    # Escalera ancha hasta el porche
    p.fill((3, 5), (1, 1), (1, 1), "minecraft:birch_stairs", **{**STAIR, "facing": "south"})
    p.fill((3, 5), (0, 0), (0, 0), "minecraft:birch_stairs", **{**STAIR, "facing": "south"})
    p.fill((3, 5), (0, 0), (1, 1), PORCH)
    p.door(4, front, y=2)
    for x in (2, 6):
        p.window(x, 3, front, "north")
        p.window(x, 3, back, "south")
        p.set(x, 2, 3, P + FLOWERS[color], facing="north")
    p.set(1, 2, 3, "homestead:mecedora", facing="north")
    p.set(4, 5, 2, WHITE_POST, axis="x")
    p.lamp(4, 4, 2, hanging=True)
    p.bed(1, 2, 8, COLORS[color])
    p.bed(7, 2, 8, COLORS[color])
    p.set(3, 2, 9, "homestead:hamaca", facing="east", part="foot")
    p.set(4, 2, 9, "homestead:hamaca", facing="east", part="head")
    p.chest(5, 2, 9, "north", "minecraft:chests/village/village_fisher")
    p.set(1, 2, 5, "homestead:table_birch")
    p.set(1, 3, 5, "homestead:lampara", facing="south", lit=True)
    p.set(1, 2, 6, "homestead:chair_birch", facing="north")
    block, props = JOBS[job]
    p.set(7, 2, 5, block, **props)
    p.fill((1, 7), (5, 5), (7, 7), WHITE_POST, axis="x")
    p.lamp(4, 4, 7, hanging=True)
    for x in (3, 5):
        p.spawn(x, 1, 7, VILLAGERS, PORCH)
    p.entrance(4, 0, "minecraft:birch_stairs" + STAIR_JSON)
    p.save()


def boatyard():
    """Astillero: una lancha a medio hacer sobre la arena, con sus costillas a la vista, tablas y herramientas."""
    p = Piece("costero/astillero", (11, 7, 15), "azul")
    c = 5
    p.fill((0, 10), (0, 0), (0, 14), SAND)
    p.fill((0, 10), (1, 6), (0, 14), AIR)
    p.fill((c, c), (1, 1), (3, 12), "minecraft:dark_oak_log", axis="z")
    for z, half in zip(range(3, 13), (0, 1, 2, 2, 2, 2, 2, 2, 2, 2)):
        done = z < 9
        for x in {c - half, c + half}:
            p.fill((x, x), (2, 3), (z, z), "minecraft:spruce_planks" if done or z == 12 else RAIL)
        if done and half:
            p.fill((c - half + 1, c + half - 1), (1, 1), (z, z), "minecraft:spruce_planks")
            for x in {c - half, c + half}:
                p.set(x, 3, z, BOARDS["azul"])
    p.fill((c - 2, c + 2), (2, 3), (12, 12), "minecraft:spruce_planks")
    p.fill((c, c), (2, 5), (6, 6), RAIL)
    p.set(c, 6, 6, "minecraft:white_wool")
    p.fill((0, 2), (1, 1), (12, 13), "minecraft:stripped_spruce_log", axis="x")
    p.fill((0, 1), (2, 2), (12, 12), "minecraft:stripped_spruce_log", axis="x")
    p.set(9, 1, 5, "minecraft:fletching_table")
    p.set(9, 1, 6, "minecraft:crafting_table")
    p.set(9, 1, 8, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
    p.set(1, 1, 4, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=False, signal_fire=False, waterlogged=False)
    for x in (0, 10):
        p.set(x, 1, 0, GUADUA, axis="y")
        p.lamp(x, 2, 0)
        for z in (3, 7, 11):
            p.set(x, 1, z, FENCE)
    p.spawn(c, 0, 1, VILLAGERS, SAND)
    p.entrance(c, 1, AIR)
    p.save()


def ramp_down():
    """Tramo de calle de la plaza a la orilla. Donde ya hay agua queda de tablas."""
    p = Piece("costero/muelle/bajada", (7, 5, 13))
    p.fill((0, 6), (0, 0), (0, 12), STONE)
    p.fill((0, 6), (1, 4), (0, 12), AIR)
    pier_ends(p, 12, "costero/muelle")
    p.save()


def pier_ends(p, last, next_pool):
    """Une por el lado de tierra (z = 0) y sigue hacia el mar; los nombres distintos impiden que se ponga al revés."""
    x = p.size[0] // 2
    p.jigsaw(x, 1, 0, "north", MOD + "muelle", MOD + "tierra", "minecraft:empty")
    if next_pool:
        p.jigsaw(x, 1, last, "south", MOD + "mar", MOD + "muelle", MOD + next_pool)


def deck(p, xs, zs):
    """Tablado un bloque por encima del agua. Sigue el agua columna a columna, así que y = 0 es la superficie."""
    p.fill(xs, (1, 1), zs, DECK)
    p.fill(xs, (2, 5), zs, AIR)


def pier():
    """Muelle largo de 7 de ancho: cabe un vehículo hasta la punta."""
    p = Piece("costero/muelle/tramo", (7, 6, 20))
    deck(p, (0, 6), (0, 19))
    for z in range(1, 20, 6):
        for x in (0, 6):
            p.fill((x, x), (0, 1), (z, z), PILE, axis="y")
            p.set(x, 2, z, RAIL)
            p.lamp(x, 3, z)
            if z + 1 < 20:
                p.set(x, 2, z + 1, RAIL)
    p.set(0, 2, 10, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
    p.set(6, 2, 16, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
    p.cells.pop((3, 1, 0)), p.cells.pop((3, 1, 19))
    pier_ends(p, 19, "costero/punta")
    for z in (0, 19):  # La unión ocupa el lugar de una tabla y se vuelve tabla
        p.cells[3, 1, z][2]["final_state"] = DECK
    p.save()


def pier_head():
    """Punta en T con quiosco de paja, dos atracaderos con bote y bancas para pescar."""
    p = Piece("costero/muelle/punta", (17, 13, 16))
    c = 8
    deck(p, (c - 3, c + 3), (0, 6))
    deck(p, (0, 16), (7, 15))
    p.fill((0, 16), (6, 12), (7, 15), AIR)
    for x, z in ((5, 1), (11, 1), (0, 7), (16, 7), (0, 15), (16, 15), (5, 15), (11, 15), (5, 7), (11, 7)):
        p.fill((x, x), (0, 1), (z, z), PILE, axis="y")
        if (x, z) in ((0, 7), (16, 7), (0, 15), (16, 15)):
            p.set(x, 2, z, RAIL)
            p.lamp(x, 3, z)
    # Quiosco de 7x7
    for x in (c - 3, c + 3):
        for z in (8, 14):
            p.fill((x, x), (2, 5), (z, z), GUADUA, axis="y")
    for i in range(-2, 3):
        for x, z, axis in ((c + i, 8, "x"), (c + i, 14, "x"), (c - 3, 11 + i, "z"), (c + 3, 11 + i, "z")):
            p.set(x, 5, z, GUADUA, axis=axis)
    pyramid(p, c, 11, 6, 4, THATCH)
    p.fill((c - 2, c + 2), (5, 5), (11, 11), GUADUA, axis="x")
    p.lamp(c, 4, 11, hanging=True)
    p.set(c - 2, 2, 13, "homestead:hamaca", facing="east", part="foot")
    p.set(c - 1, 2, 13, "homestead:hamaca", facing="east", part="head")
    p.set(c + 2, 2, 13, "homestead:table_birch")
    p.set(c + 1, 2, 13, "homestead:silla_rimax_roja", facing="east")
    for x in (2, 14):
        p.set(x, 2, 14, "homestead:silla_rimax_blanca", facing="south")
    for x in (3, 13):
        p.entity(x, 2, 3, "minecraft:oak_boat")
    pier_ends(p, 15, None)
    p.cells[c, 1, 0][2]["final_state"] = DECK
    p.save()


def build():
    plaza()
    lighthouse()
    fish_market()
    restaurant()
    boatyard()
    houses = (("azul", ZINC, "bibliotecario"), ("rojo", THATCH, "granjero"), ("amarillo", ZINC, "cartografo"), ("verde", THATCH, "pastor"))
    for house in houses:
        shore_house(*house)
    for i, color in enumerate(COLORS):
        balcony_house("costero/balcon_" + color, color, "blanco", (THATCH, ZINC)[i % 2], BOARDS[color])
    ramp_down()
    pier()
    pier_head()
    streets("costero")

    for name in ("plaza", "faro", "mercado", "restaurante"):
        pool("costero/" + name, [("costero/" + name, 1)])
    follow = {"street_piece": MOD + "calle_ancha"}
    pool("costero/bajada", [("costero/muelle/bajada", 1)], **follow)
    pool("costero/muelle", [("costero/muelle/tramo", 1)], street_piece={"processors": []})
    pool("costero/punta", [("costero/muelle/punta", 1)], street_piece={"processors": []})
    pool("costero/casas", [(f"costero/isla_{h[0]}", 5) for h in houses] + [(f"costero/balcon_{c}", 3) for c in COLORS]
         + [("casas/" + job, 1) for job in JOBS] + [("costero/astillero", 5)])
    dump(DATA / "tags/worldgen/biome/has_structure/pueblo_costero.json", {"values": ["minecraft:beach"]})
