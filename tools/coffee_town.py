"""Pueblo cafetero de los bosques: plaza con palmas de cera y quiosco, iglesia de torre, café, cooperativa, mirador de
guadua, casas de corredor y calles anchas.

Lo llama build_town.py. Las piezas quedan en structure/cafetero; la tienda, el taller y las casas de oficio son las del
pueblo colonial.
"""
from build_town import (BASE, BASES, DATA, EARTH, FLOOR, FLOWERS, JOBS, MOD, OLD_ROOF, NEW_ROOF, P, POST, STEP, STONE, VILLAGERS,
                        WALL, COLORS, Piece, balcony_house, beam_with_lamp, dump, pool, shell, stairs_of, stall)

GUADUA, MAT, FENCE = P + "guadua", P + "esterilla_guadua", P + "cerca_guadua"
AIR, GRASS, BRICK = "minecraft:air", "minecraft:grass_block", "minecraft:bricks"
LEAVES = {"persistent": True, "distance": 7, "waterlogged": False}
STAIR = {"half": "bottom", "shape": "straight", "waterlogged": False}
STAIR_JSON = "[facing=south,half=bottom,shape=straight,waterlogged=false]"
BIOMES = ["forest", "flower_forest", "birch_forest", "old_growth_birch_forest", "cherry_grove", "sparse_jungle"]


def pyramid(p, cx, cz, y, radius, roof=NEW_ROOF):
    """Techo de cuatro aguas centrado en (cx, cz): un anillo de escaleras por piso y un bloque en la punta."""
    for step in range(radius):
        r = radius - step
        for i in range(-r + 1, r):
            p.set(cx + i, y + step, cz - r, stairs_of(roof), **{**STAIR, "facing": "south"})
            p.set(cx + i, y + step, cz + r, stairs_of(roof), **{**STAIR, "facing": "north"})
            p.set(cx - r, y + step, cz + i, stairs_of(roof), **{**STAIR, "facing": "east"})
            p.set(cx + r, y + step, cz + i, stairs_of(roof), **{**STAIR, "facing": "west"})
        for dx, dz, facing, shape in ((-r, -r, "south", "outer_left"), (r, -r, "south", "outer_right"),
                                      (-r, r, "north", "outer_right"), (r, r, "north", "outer_left")):
            p.set(cx + dx, y + step, cz + dz, stairs_of(roof), **{**STAIR, "facing": facing, "shape": shape})
    p.set(cx, y + radius, cz, roof)


def palm_crown(p, x, y, z):
    """Penacho de palma sobre el tronco: hojas largas que caen y cortas en diagonal."""
    leaf = lambda dx, dy, dz: p.set(x + dx, y + dy, z + dz, "minecraft:jungle_leaves", **LEAVES)
    leaf(0, 0, 0)
    leaf(0, 1, 0)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        leaf(dx, 0, dz)
        leaf(2 * dx, 0, 2 * dz)
        leaf(3 * dx, -1, 3 * dz)
        leaf(3 * dx, -2, 3 * dz)
    for dx in (-1, 1):
        for dz in (-1, 1):
            leaf(dx, 0, dz)
            leaf(2 * dx, -1, 2 * dz)


def wax_palm(p, x, z, y, height):
    """Palma de cera: tronco pálido y anillado, muy alto, con un penacho de hojas que caen."""
    p.fill((x, x), (y, y + height - 1), (z, z), "minecraft:birch_log", axis="y")
    palm_crown(p, x, y + height, z)


def lamp_post(p, x, z, color):
    p.fill((x, x), (1, 2), (z, z), P + BASES[color])
    p.lamp(x, 3, z)


def garden(p, cx, cz, color, flowers, height):
    """Jardinera de 5x5 con una palma de cera al centro y flores de dos clases."""
    p.walls((cx - 2, cx + 2), (1, 1), (cz - 2, cz + 2), P + BASES[color])
    p.fill((cx - 1, cx + 1), (1, 1), (cz - 1, cz + 1), GRASS, snowy=False)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            p.set(cx + dx, 2, cz + dz, "minecraft:" + flowers[(dx + dz) % 2])
    wax_palm(p, cx, cz, 2, height)


def kiosk(p, c, roof=NEW_ROOF):
    """Quiosco de guadua de 7x7 abierto por los cuatro lados, centrado en (c, c)."""
    p.fill((c - 2, c + 2), (1, 1), (c - 2, c + 2), P + "adoquin_colonial_slab", type="bottom", waterlogged=False)
    for dx in (-3, 3):
        for dz in (-3, 3):
            p.fill((c + dx, c + dx), (1, 4), (c + dz, c + dz), GUADUA, axis="y")
    for i in range(-2, 3):
        for x, z, axis in ((c + i, c - 3, "x"), (c + i, c + 3, "x"), (c - 3, c + i, "z"), (c + 3, c + i, "z")):
            p.set(x, 4, z, GUADUA, axis=axis)
    for a in (-3, 3):
        for b in (-2, 2):
            p.set(c + a, 1, c + b, FENCE)
            p.set(c + b, 1, c + a, FENCE)
    pyramid(p, c, c, 5, 4, roof)
    p.fill((c - 2, c + 2), (4, 4), (c, c), GUADUA, axis="x")
    p.lamp(c, 3, c, hanging=True)


def coffee_counter(p, c):
    """Mostrador del quiosco con el café al fuego y quien lo vende."""
    p.set(c - 1, 1, c + 2, "minecraft:stripped_oak_log", axis="y")
    p.set(c + 1, 1, c + 2, "minecraft:stripped_oak_log", axis="y")
    p.set(c, 1, c + 2, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    p.set(c, 2, c + 2, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)
    p.set(c + 1, 2, c + 2, P + "maceta_geranios")
    p.entity(c - 1, 2, c + 1, "comerciocriollo:vendedor_ambulante", Variant=1)


def plaza():
    # Un lado son dos lotes de 13 y la calle de 7: si se tocaran, el juego descartaría una de las piezas
    n, c = 33, 16
    lot = 6
    p = Piece("cafetero/plaza", (n, 20, n))
    p.fill((0, n - 1), (1, 8), (0, n - 1), AIR)
    p.fill((0, n - 1), (0, 0), (0, n - 1), STONE)
    # La vía da la vuelta al parque; una franja de ladrillo marca el andén
    p.walls((c - 9, c + 9), (0, 0), (c - 9, c + 9), BRICK)
    p.fill((c, c), (0, 0), (c - 8, c + 8), BRICK)
    p.fill((c - 8, c + 8), (0, 0), (c, c), BRICK)
    gardens = (("azul", "white_tulip", "cornflower", c - 6, c - 6, 14), ("rojo", "red_tulip", "oxeye_daisy", c + 6, c - 6, 12),
               ("amarillo", "dandelion", "orange_tulip", c + 6, c + 6, 15), ("verde", "allium", "pink_tulip", c - 6, c + 6, 13))
    for color, first, second, x, z, height in gardens:
        garden(p, x, z, color, (first, second), height)
        lamp_post(p, 1 if x < c else n - 2, 1 if z < c else n - 2, color)
        # Bancas mirando al camino del centro
        side, facing = (c - 3, "west") if x < c else (c + 3, "east")
        for dz in (0, 1):
            p.set(side, 1, z + dz - (z < c), "minecraft:dark_oak_stairs", **{**STAIR, "facing": facing})
    kiosk(p, c)
    coffee_counter(p, c)
    # Campana, donde se reúnen los aldeanos, y tablero de encargos
    p.set(c, 1, c - 7, BASE)
    p.set(c, 2, c - 7, "minecraft:bell", {"id": "minecraft:bell"}, attachment="floor", facing="north", powered=False)
    p.set(c, 1, c + 7, BASE)
    p.set(c, 2, c + 7, "comerciocriollo:tablero_encargos", {"id": "comerciocriollo:tablero_encargos"}, facing="south")
    stall(p, c + 5, c - 2, "west", ("magenta", "yellow"), "letrero_sombreros",
          ((P + "maceta_novios", {}), ("minecraft:orange_carpet", {})),
          (("minecraft:magenta_wool", {}), ("minecraft:cyan_wool", {})), "comerciocriollo:artesana")
    p.set(c - 7, 1, c, STONE)
    p.set(c - 7, 2, c, "musicacriolla:pico", {"id": "musicacriolla:pico"}, facing="east", playing=False)
    for z, color in ((c - 2, "roja"), (c + 2, "azul")):
        p.set(c - 5, 1, z, "homestead:silla_rimax_" + color, facing="west")
    p.spawn(c, 0, c - 9, VILLAGERS, BRICK)
    p.spawn(3, 0, c, "minecraft:village/common/iron_golem", STONE)
    p.spawn(c, 0, c + 9, "minecraft:village/common/cats", BRICK)
    # Cuatro calles y dos lotes por lado
    lots = {("north", lot): "cafetero/iglesia", ("north", n - 1 - lot): "cafetero/mirador", ("south", lot): "cafetero/cafe",
            ("south", n - 1 - lot): "cafetero/cooperativa", ("east", lot): "taller", ("west", n - 1 - lot): "tienda"}
    for side in ("north", "south", "west", "east"):
        for at in (lot, c, n - 1 - lot):
            x, z = {"north": (at, 0), "south": (at, n - 1), "west": (0, at), "east": (n - 1, at)}[side]
            if at == c:
                p.jigsaw(x, 1, z, side, MOD + "calle_ancha", MOD + "calle_ancha", MOD + "cafetero/salidas")
            else:
                p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", MOD + lots.get((side, at), "cafetero/casas"))
    p.save()


def church():
    """Iglesia blanca y azul: torre con campanario al frente y nave a dos aguas detrás. El clérigo tiene cama y altar."""
    p = Piece("cafetero/iglesia", (11, 21, 21))
    c, front, back = 5, 5, 19
    trim = P + BASES["azul"]
    # Nave: paredes en x = 1..9 y techo que baja hacia los lados
    p.fill((1, 9), (0, 0), (front, back), FLOOR)
    p.walls((1, 9), (1, 1), (front, back), trim)
    p.walls((1, 9), (2, 5), (front, back), WALL)
    p.fill((2, 8), (1, 5), (front + 1, back - 1), AIR)
    for x in (1, 9):
        for z in (front, back):
            p.fill((x, x), (1, 5), (z, z), POST, axis="y")
    for z in range(front, back + 2):
        for x in range(11):
            y = 5 + min(x, 10 - x)
            if x == c:
                p.set(x, y, z, NEW_ROOF)
            else:
                p.set(x, y, z, NEW_ROOF + "_stairs", **{**STAIR, "facing": "east" if x < c else "west"})
            if 1 <= x <= 9 and z in (front, back):
                p.fill((x, x), (5, y - 1), (z, z), WALL)
            elif 2 <= x <= 8 and front < z < back:
                p.fill((x, x), (6, y - 1), (z, z), AIR)
    for z in (8, 11, 14):
        for x in (1, 9):
            p.fill((x, x), (3, 4), (z, z), "minecraft:light_blue_stained_glass")
    # Torre de 5x5 con cornisas azules
    p.fill((3, 7), (0, 0), (1, front), FLOOR)
    p.walls((3, 7), (1, 14), (1, front), WALL)
    for y in (1, 6, 10):
        p.walls((3, 7), (y, y), (1, front), trim)
    p.fill((4, 6), (1, 13), (2, 4), AIR)
    p.fill((4, 6), (6, 6), (2, 4), FLOOR)
    p.fill((4, 6), (10, 10), (2, 4), FLOOR)
    p.fill((4, 6), (1, 3), (front, front), AIR)
    p.fill((4, 6), (14, 14), (2, 4), WALL)
    for x, z in ((c, 1), (c, front), (3, 3), (7, 3)):
        p.fill((x, x), (11, 13), (z, z), AIR)
        p.set(x, 11, z, P + "balcon_azul")
    p.set(c, 13, 3, "minecraft:bell", {"id": "minecraft:bell"}, attachment="ceiling", facing="north", powered=False)
    p.fill((c, c), (4, 5), (1, 1), "minecraft:light_blue_stained_glass")
    for x, side in ((3, "west"), (7, "east")):
        p.window(x, 2, 3, side)
    p.window(c, 8, 1, "north")
    pyramid(p, c, 3, 15, 3)
    p.set(c, 19, 3, "minecraft:dark_oak_fence", north=False, south=False, east=False, west=False, waterlogged=False)
    p.door(c, 1)
    p.set(c, 0, 0, STONE)
    p.entrance(c, 0, STEP + STAIR_JSON)
    for x in (4, 6):
        p.set(x, 1, 0, P + FLOWERS["azul"], facing="north")
    p.lamp(c, 5, 3, hanging=True)
    # Bancas, altar y cama del clérigo
    for z in (8, 10, 12, 14):
        for x in (2, 3, 4, 6, 7, 8):
            p.set(x, 1, z, "minecraft:dark_oak_stairs", **{**STAIR, "facing": "north"})
    p.fill((c, c), (1, 1), (6, 15), "minecraft:light_blue_carpet")
    p.fill((2, 8), (0, 0), (16, 18), STONE)
    p.set(c, 1, 18, "minecraft:brewing_stand", {"id": "minecraft:brewing_stand"},
          has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)
    for x in (4, 6):
        p.set(x, 1, 18, BASE)
        p.lamp(x, 2, 18)
    p.fill((c, c), (3, 5), (back, back), "minecraft:yellow_stained_glass")
    p.bed(2, 1, 17, "blue")
    p.chest(8, 1, 18, "west", "minecraft:chests/village/village_temple")
    for z in (9, 14):
        p.fill((2, 8), (6, 6), (z, z), POST, axis="x")
        p.lamp(c, 5, z, hanging=True)
    p.spawn(c, 0, 16, VILLAGERS, STONE)
    p.save()


def cafe():
    """Café y panadería de dos pisos: barra y mesas abajo, salón con hamaca y balcón arriba."""
    p = shell("cafetero/cafe", 11, 12, wall_h=7, color="verde")
    trim = P + BASES["verde"]
    p.fill((0, 10), (4, 4), (0, 0), FLOOR)
    p.fill((1, 9), (4, 4), (2, 9), FLOOR)
    p.walls((0, 10), (4, 4), (1, 10), POST)
    p.fill((0, 10), (5, 5), (0, 0), P + "balcon_amarillo")
    for x in (0, 10):
        p.set(x, 6, 0, P + "balcon_amarillo")
        p.set(x, 0, 0, trim)
        p.fill((x, x), (1, 3), (0, 0), POST, axis="y")
        for z in (3, 7):
            for y in (2, 6):
                p.window(x, y, z, "west" if x == 0 else "east")
    # Vitrina ancha a cada lado de la puerta
    for x in (2, 3, 7, 8):
        p.fill((x, x), (2, 3), (1, 1), "minecraft:glass_pane")
        p.set(x, 1, 0, P + FLOWERS["verde"], facing="north")
    p.door(5, 1, y=5)
    for x in (2, 8):
        p.window(x, 6, 1, "north")
    p.set(4, 3, 0, P + "letrero_panaderia", facing="north")
    # Barra al fondo
    p.fill((3, 8), (1, 1), (6, 6), "minecraft:dark_oak_slab", type="top", waterlogged=False)
    p.set(4, 2, 6, "minecraft:cake", bites=0)
    p.set(7, 2, 6, P + "maceta_novios")
    p.set(3, 1, 9, "minecraft:smoker", {"id": "minecraft:smoker"}, facing="north", lit=False)
    p.set(4, 1, 9, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="north", open=False)
    p.set(5, 1, 9, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    p.set(5, 2, 9, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)
    p.tall(6, 1, 9, "homestead:nevera", "north")
    p.entity(5, 1, 7, "comerciocriollo:panadera")
    for x, color in ((2, "roja"), (8, "blanca")):
        p.set(x, 1, 3, "homestead:table")
        p.set(x, 1, 4, "homestead:silla_rimax_" + color, facing="north")
        p.set(x, 1, 2, "homestead:silla_rimax_" + color, facing="south")
    p.lamp(5, 3, 4, hanging=True)
    p.bed(9, 1, 8, "green")
    p.bed(8, 1, 8, "green")
    p.fill((1, 1), (1, 4), (9, 9), "minecraft:ladder", facing="north", waterlogged=False)
    p.spawn(4, 0, 4, VILLAGERS, FLOOR)
    p.spawn(6, 0, 4, VILLAGERS, FLOOR)
    # Salón de arriba
    for x in (3, 7):
        p.set(x, 5, 4, "homestead:table")
        p.set(x, 6, 4, "homestead:lampara", facing="south", lit=True)
        p.set(x - 1, 5, 4, "homestead:chair", facing="east")
        p.set(x + 1, 5, 4, "homestead:chair", facing="west")
    p.set(5, 5, 9, "homestead:hamaca", facing="east", part="foot")
    p.set(6, 5, 9, "homestead:hamaca", facing="east", part="head")
    p.set(9, 5, 9, "homestead:mecedora", facing="west")
    p.rana(3, 5, 9)
    p.chest(9, 5, 7, "west", "minecraft:chests/village/village_plains_house")
    beam_with_lamp(p, 8, 5)
    p.save()


def cooperative():
    """Cooperativa de café: bodega de tapia con bultos y, atrás, el patio donde se seca el grano bajo techo de vidrio."""
    p = Piece("cafetero/cooperativa", (13, 11, 21), "rojo", EARTH, OLD_ROOF)
    back = 10
    p.fill((0, 12), (0, 0), (1, back), STONE)
    p.walls((0, 12), (1, 4), (1, back), EARTH)
    p.fill((1, 11), (1, 4), (2, back - 1), AIR)
    p.gable_roof(4, 12, (1, back))
    p.fill((0, 12), (1, 3), (0, 0), AIR)
    for x in (0, 4, 8, 12):
        for z in (1, back):
            p.fill((x, x), (1, 4), (z, z), POST, axis="y")
    # Portón al frente y salida al patio
    for z in (1, back):
        p.fill((5, 7), (1, 3), (z, z), AIR)
        p.fill((5, 7), (4, 4), (z, z), POST, axis="x")
    p.fill((5, 7), (0, 0), (0, 0), STEP, **{**STAIR, "facing": "south"})
    p.entrance(6, 0, STEP + STAIR_JSON)
    for x in (2, 10):
        p.window(x, 2, 1, "north")
        p.set(x, 1, 0, P + FLOWERS["rojo"], facing="north")
    for x, side in ((0, "west"), (12, "east")):
        p.window(x, 3, 5, side)
    # Bultos de café, estiba y báscula
    for x, z, high in ((1, 2, 2), (1, 3, 3), (1, 4, 2), (2, 3, 1), (2, 2, 1), (11, 6, 2), (11, 7, 3), (10, 7, 1), (11, 8, 2)):
        p.fill((x, x), (1, high), (z, z), "minecraft:brown_wool")
    p.set(10, 1, 3, "homestead:table")
    p.set(10, 2, 3, "minecraft:heavy_weighted_pressure_plate", power=0)
    p.set(11, 1, 3, "homestead:chair", facing="west")
    p.set(11, 1, 2, "minecraft:lectern", {"id": "minecraft:lectern"}, facing="west", has_book=False, powered=False)
    p.set(3, 1, 9, "minecraft:composter", level=0)
    p.chest(9, 1, 9, "north", "minecraft:chests/village/village_plains_house")
    p.bed(1, 1, 8, "red")
    p.bed(2, 1, 8, "red")
    p.fill((1, 11), (5, 5), (5, 5), POST, axis="x")
    for x in (3, 9):
        p.lamp(x, 4, 5, hanging=True)
    p.spawn(5, 0, 5, VILLAGERS, STONE)
    p.spawn(7, 0, 5, VILLAGERS, STONE)
    # Patio de secado: los tendidos de café son alfombras
    p.fill((0, 12), (0, 0), (11, 20), STONE)
    p.fill((0, 12), (1, 5), (12, 20), AIR)
    for xs in ((1, 4), (8, 11)):
        p.fill(xs, (1, 1), (13, 18), "minecraft:brown_carpet")
        for x in xs:
            for z in (13, 18):
                p.fill((x, x), (1, 3), (z, z), GUADUA, axis="y")
        p.fill(xs, (4, 4), (13, 18), "minecraft:glass")
    for x in range(13):
        if x not in (5, 6, 7):
            p.set(x, 1, 20, FENCE)
    for z in range(12, 21):
        for x in (0, 12):
            p.set(x, 1, z, FENCE)
    for x in (4, 8):
        p.set(x, 1, 20, GUADUA, axis="y")
        p.lamp(x, 2, 20)
    p.save()


def lookout():
    """Mirador de guadua de tres pisos, para ver el pueblo y los cafetales desde arriba. Se sube por la escalera del centro."""
    p = Piece("cafetero/mirador", (11, 21, 11), "verde")
    c = 5
    p.fill((0, 10), (0, 0), (0, 10), STONE)
    p.fill((0, 10), (1, 14), (0, 10), AIR)
    for x in (1, 9):
        for z in (1, 9):
            p.fill((x, x), (1, 14), (z, z), GUADUA, axis="y")
    for deck in (5, 10):
        p.fill((0, 10), (deck, deck), (0, 10), MAT)
        p.walls((1, 9), (deck - 1, deck - 1), (1, 9), GUADUA)
        for i in range(2, 9):
            for x, z, axis in ((i, 1, "x"), (i, 9, "x"), (1, i, "z"), (9, i, "z")):
                p.set(x, deck - 1, z, GUADUA, axis=axis)
        p.walls((0, 10), (deck + 1, deck + 1), (0, 10), FENCE)
        for x in (0, 10):
            for z in (0, 10):
                p.set(x, deck + 1, z, GUADUA, axis="y")
                p.lamp(x, deck + 2, z)
    # Riostras en cruz en los costados del primer piso y bancas abajo
    for z in (1, 9):
        for x, y in ((2, 1), (3, 2), (7, 2), (8, 1)):
            p.set(x, y, z, FENCE)
        for x in (2, 3, 7, 8):
            p.set(x, 3, z, FENCE)
    p.fill((c, c), (1, 13), (c + 1, c + 1), GUADUA, axis="y")
    p.fill((c, c), (1, 10), (c, c), "minecraft:ladder", facing="north", waterlogged=False)
    p.set(3, 6, 8, "homestead:hamaca", facing="east", part="foot")
    p.set(4, 6, 8, "homestead:hamaca", facing="east", part="head")
    for x in (3, 7):
        p.set(x, 1, 8, "minecraft:dark_oak_stairs", **{**STAIR, "facing": "south"})
        p.set(x, 11, 8, "homestead:mecedora", facing="north")
    p.walls((1, 9), (14, 14), (1, 9), GUADUA)
    pyramid(p, c, c, 15, 5, OLD_ROOF)
    p.fill((2, 8), (14, 14), (c, c), GUADUA, axis="x")
    p.set(c, 13, 4, P + "farol_colonial", hanging=True, waterlogged=False)
    p.set(c, 14, 4, GUADUA, axis="z")
    p.entrance(c, 0, STEP + STAIR_JSON)
    p.save()


def corridor_house(color, trim, job):
    """Casa de corredor: portal con baranda, sillas y flores al frente. Viven dos aldeanos y hay un puesto de trabajo."""
    p = Piece("cafetero/corredor_" + color, (11, 10, 11), color)
    back, rail = 9, P + "balcon_" + trim
    p.fill((0, 10), (0, 0), (0, back), FLOOR)
    p.walls((0, 10), (1, 1), (3, back), P + BASES[color])
    p.walls((0, 10), (2, 3), (3, back), WALL)
    p.fill((1, 9), (1, 3), (4, back - 1), AIR)
    p.fill((0, 10), (1, 3), (0, 2), AIR)
    p.gable_roof(4, 11, (3, back))
    p.fill((1, 9), (4, 6), (3, 3), WALL)
    p.fill((1, 9), (4, 4), (back, back), WALL)
    for x in (0, 10):
        for z in (3, back):
            p.fill((x, x), (1, 3), (z, z), POST, axis="y")
        for z in (1, 2):
            p.set(x, 1, z, rail)
        p.window(x, 2, 6, "west" if x == 0 else "east")
    for x in (0, 4, 6, 10):
        p.fill((x, x), (1, 3), (0, 0), POST, axis="y")
    for x in (1, 2, 3, 7, 8, 9):
        p.set(x, 1, 0, rail)
    p.door(5, 3)
    for x in (2, 8):
        p.window(x, 2, 3, "north")
        p.window(x, 2, back, "south")
        p.set(x, 1, 2, P + FLOWERS[color], facing="north")
    p.set(1, 1, 1, "homestead:mecedora", facing="north")
    p.set(8, 1, 1, "homestead:hamaca", facing="east", part="foot")
    p.set(9, 1, 1, "homestead:hamaca", facing="east", part="head")
    p.set(5, 4, 1, POST, axis="x")
    p.lamp(5, 3, 1, hanging=True)
    p.bed(1, 1, 7, COLORS[color])
    p.bed(9, 1, 7, COLORS[color])
    p.tall(3, 1, 8, "homestead:armario", "north")
    p.chest(7, 1, 8, "north", "minecraft:chests/village/village_plains_house")
    p.set(1, 1, 4, "homestead:table")
    p.set(1, 2, 4, "homestead:lampara", facing="south", lit=True)
    p.set(2, 1, 4, "homestead:chair", facing="west")
    block, props = JOBS[job]
    p.set(9, 1, 4, block, **props)
    beam_with_lamp(p, 4, 6)
    p.spawn(4, 0, 6, VILLAGERS, FLOOR)
    p.spawn(6, 0, 6, VILLAGERS, FLOOR)
    p.entrance(5, 0, STEP + STAIR_JSON)
    p.save()


def coffee_plot():
    """Cafetal del pueblo: cuatro surcos de café y uno de plátano que da sombra, regados por dos acequias."""
    p = Piece("cafetero/cafetal", (11, 5, 13), "amarillo")
    p.fill((0, 10), (0, 0), (0, 12), GRASS, snowy=False)
    p.fill((0, 10), (1, 4), (0, 12), AIR)
    p.walls((0, 10), (1, 1), (0, 12), FENCE)
    for z in range(3, 11):
        for x in (1, 2, 4, 6, 8, 9):
            p.set(x, 0, z, "minecraft:farmland", moisture=7)
            p.set(x, 1, z, "gastronomia:coffee_crop", age=(x + 2 * z) % 4)
        for x in (3, 7):
            p.set(x, 0, z, "minecraft:water", level=0)
        if z % 3 == 0:
            for y, half in ((1, "lower"), (2, "upper")):
                p.set(5, y, z, "gastronomia:mata_platano", age=3, half=half)
        else:
            p.set(5, 0, z, "minecraft:dirt_path")
    p.set(8, 1, 1, "minecraft:composter", level=0)
    p.set(2, 1, 1, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="up", open=False)
    for x in (0, 10):
        for z in (0, 12):
            p.set(x, 1, z, GUADUA, axis="y")
            p.lamp(x, 2, z)
    p.spawn(5, 0, 1, VILLAGERS, GRASS)
    p.entrance(5, 1, "minecraft:dark_oak_fence_gate[facing=south,in_wall=false,open=false,powered=false]")
    p.save()


def street(town, name, length, look, lots=(), end=True, lamps=()):
    """Calle de 5 bloques de ancho, donde caben la chiva y el Yipao, con andén a cada lado. look: (andén, calzada, poste).

    El andén también evita que crezcan árboles pegados a la vía.
    """
    kerb, paving, post = look
    p = Piece(f"{town}/calles/{name}", (7, 5, length))
    streets = f"{MOD}{town}/calles"
    p.fill((0, 6), (0, 0), (0, length - 1), kerb)
    p.fill((1, 5), (0, 0), (0, length - 1), paving)
    p.fill((0, 6), (1, 4), (0, length - 1), AIR)
    p.jigsaw(3, 1, 0, "north", MOD + "calle_ancha", MOD + "calle_ancha", streets if end else "minecraft:empty")
    if end:
        p.jigsaw(3, 1, length - 1, "south", MOD + "calle_ancha", MOD + "calle_ancha", streets)
    for z in lots:
        for x, side in ((0, "west"), (6, "east")):
            p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", f"{MOD}{town}/casas")
    for x, z, color in lamps:
        post(p, x, z, color)
    p.save()


def crossroad(town, look):
    kerb, paving, _ = look
    p = Piece(f"{town}/calles/cruce", (7, 5, 7))
    p.fill((0, 6), (0, 0), (0, 6), paving)
    p.walls((2, 4), (0, 0), (2, 4), kerb)
    p.fill((0, 6), (1, 4), (0, 6), AIR)
    for x, z, side in ((3, 0, "north"), (3, 6, "south"), (0, 3, "west"), (6, 3, "east")):
        p.jigsaw(x, 1, z, side, MOD + "calle_ancha", MOD + "calle_ancha", f"{MOD}{town}/calles")
    p.save()


def streets(town, kerb=BRICK, paving=STONE, surface="calle_ancha", post=lamp_post):
    """Las piezas de calle de un pueblo y sus listas. Las casas salen de la lista «casas» del mismo pueblo.

    kerb y paving deben estar en la etiqueta «calles»; surface es la lista de procesadores que las acomoda al terreno.
    """
    look = (kerb, paving, post)
    street(town, "salida", 13, look, lamps=((0, 6, "rojo"), (6, 6, "azul")))
    street(town, "recta", 26, look, lots=(6, 19), lamps=((0, 12, "amarillo"), (6, 13, "verde")))
    street(town, "final", 3, look, end=False, lamps=((1, 2, "azul"), (5, 2, "azul")))
    crossroad(town, look)
    follow = {"street_piece": MOD + surface}
    pool(town + "/salidas", [(town + "/calles/salida", 1)], **follow)
    pool(town + "/calles", [(town + "/calles/recta", 4), (town + "/calles/cruce", 1)], f"{MOD}{town}/finales", **follow)
    pool(town + "/finales", [(town + "/calles/final", 1)], **follow)


def build():
    plaza()
    church()
    cafe()
    cooperative()
    lookout()
    coffee_plot()
    # Color, color de la baranda y oficio de cada casa de corredor
    corridors = (("azul", "amarillo", "granjero"), ("rojo", "verde", "bibliotecario"),
                 ("amarillo", "azul", "pastor"), ("verde", "rojo", "cartografo"))
    for house in corridors:
        corridor_house(*house)
    # Casas de balcón de dos colores
    balconies = (("azul", "rojo"), ("rojo", "amarillo"), ("amarillo", "verde"), ("verde", "azul"))
    for i, (color, balcony) in enumerate(balconies):
        balcony_house("cafetero/balcon_" + color, color, balcony, (OLD_ROOF, NEW_ROOF)[i % 2])
    streets("cafetero")

    for name in ("plaza", "iglesia", "cafe", "cooperativa", "mirador"):
        pool("cafetero/" + name, [("cafetero/" + name, 1)])
    pool("cafetero/casas", [(f"cafetero/corredor_{h[0]}", 4) for h in corridors] + [(f"cafetero/balcon_{b[0]}", 4) for b in balconies]
         + [("casas/" + job, 1) for job in JOBS] + [("cafetero/cafetal", 6)])
    dump(DATA / "tags/worldgen/biome/has_structure/pueblo_cafetero.json", {"values": ["minecraft:" + b for b in BIOMES]})
