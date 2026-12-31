"""Pueblo boyacense de tierra fría: plaza empedrada con pila de piedra, iglesia de dos torres, alfarería con horno, taller
de ruanas, molino de agua, panadería de amasijos, casonas de balcón verde, casas de adobe con chimenea, papales y apriscos.

Lo llama build_town.py. Las piezas quedan en structure/boyacense. El empedrado y la andesita pulida son la calle: no deben
quedar a la vista encima de nada más, o TownStreets los tomaría por calle. En tierra fría el agua a cielo abierto se
congela, así que el riego va en losas inundadas, que no se congelan.
"""
from build_town import (BASES, COLORS, DATA, EARTH, FLOOR, FLOWERS, JOBS, MOD, OLD_ROOF, P, POST, SIDES, STONE, WALL, Piece,
                        balcony_house, beam_with_lamp, dump, pool, shell, shop, stairs_of, stall, workshop)
from coffee_town import AIR, GRASS, LEAVES, MAT, STAIR, STAIR_JSON, pyramid, streets

PAVING, KERB = "minecraft:cobblestone", "minecraft:polished_andesite"
ROCK, BLOCKS, DRY_WALL = "minecraft:andesite", "minecraft:stone_bricks", "minecraft:andesite_wall"
BRICK, DIRT, WOOD = "minecraft:bricks", "minecraft:coarse_dirt", "minecraft:spruce_log"
STEP = "minecraft:stone_brick_stairs" + STAIR_JSON
VILLAGERS = "minecraft:village/taiga/villagers"
CHEST = "minecraft:chests/village/village_taiga_house"
BIOMES = ["taiga", "snowy_taiga", "old_growth_pine_taiga", "old_growth_spruce_taiga", "snowy_plains", "grove",
          "windswept_hills", "windswept_forest"]


# --- Partes ----------------------------------------------------------------------------------------------------------

def lamp_post(p, x, z, _color=None):
    p.fill((x, x), (1, 2), (z, z), BLOCKS)
    p.lamp(x, 3, z)


def fire(p, x, y, z, pot=False):
    p.set(x, y, z, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    if pot:
        p.set(x, y + 1, z, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)


def barrel(p, x, y, z, facing="up"):
    p.set(x, y, z, "minecraft:barrel", {"id": "minecraft:barrel"}, facing=facing, open=False)


def pot(p, x, y, z, facing="north"):
    p.set(x, y, z, "minecraft:decorated_pot", {"id": "minecraft:decorated_pot"}, facing=facing, cracked=False, waterlogged=False)


def chimney(p, x, z, top, block=ROCK):
    """Fogón y chimenea que echa humo: una fogata arriba, tapada por cuatro compuertas."""
    p.set(x, 1, z, "minecraft:furnace", {"id": "minecraft:furnace"}, facing="north", lit=False)
    p.fill((x, x), (2, top - 1), (z, z), block)
    fire(p, x, top, z)
    for side, (dx, dz) in SIDES.items():
        if 0 <= x + dx < p.size[0]:
            p.set(x + dx, top, z + dz, "minecraft:spruce_trapdoor", facing=side, half="bottom", open=True, powered=False, waterlogged=False)


def dry_walls(p):
    """Al generar no se recalculan las uniones: los muros de piedra deben quedar conectados aquí."""
    for (x, y, z), (block, props, _) in p.cells.items():
        if block == DRY_WALL:
            near = {side: p.cells.get((x + dx, y, z + dz), ("",))[0] for side, (dx, dz) in SIDES.items()}
            # La unión con la calle (jigsaw) se vuelve portillo al generar
            joined = {side: near[side] in (DRY_WALL, BLOCKS, ROCK, POST, WOOD, "minecraft:jigsaw") or near[side].endswith("_fence_gate")
                      for side in SIDES}
            props.update({side: "low" if joined[side] else "none" for side in SIDES})
            straight = joined["north"] == joined["south"] != joined["east"] == joined["west"]
            props.update(up=str(not straight).lower(), waterlogged="false")


def move(p, dx, size):
    """Corre la pieza hacia el oriente y le cambia el tamaño, para dejar la puerta al centro de un lote más ancho."""
    p.cells = {(x + dx, y, z): cell for (x, y, z), cell in p.cells.items()}
    for e in p.entities:
        e["blockPos"][0] += dx
        e["pos"][0] = type(e["pos"][0])(e["pos"][0] + dx)
    p.size = size


def yard(p, zs, ground=GRASS):
    """Solar detrás de la casa, del mismo ancho."""
    w, h, _ = p.size
    p.size = (w, h, zs[1] + 1)
    p.fill((0, w - 1), (0, 0), zs, ground, **({"snowy": False} if ground == GRASS else {}))
    p.fill((0, w - 1), (1, 5), zs, AIR)
    eave = zs[0] - 1  # Franja bajo el alero: sin cercarla, los animales se salen por ahí
    p.fill((0, w - 1), (0, 0), (eave, eave), ground, **({"snowy": False} if ground == GRASS else {}))
    p.fill((0, w - 1), (1, 2), (eave, eave), AIR)
    for x in (0, w - 1):
        p.fill((x, x), (1, 1), (eave, zs[1]), DRY_WALL)
    p.fill((0, w - 1), (1, 1), (zs[1], zs[1]), DRY_WALL)


def walnut(p, x, z):
    """Nogal en su era de piedra, de copa redonda."""
    p.walls((x - 2, x + 2), (1, 1), (z - 2, z + 2), "minecraft:stone_brick_slab")
    p.fill((x - 1, x + 1), (0, 0), (z - 1, z + 1), GRASS, snowy=False)
    p.fill((x, x), (1, 6), (z, z), "minecraft:oak_log", axis="y")
    for y, r in ((5, 2), (6, 3), (7, 2), (8, 1)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if (dx or dz or y > 6) and dx * dx + dz * dz <= r * r + 1:
                    p.set(x + dx, y, z + dz, "minecraft:oak_leaves", **LEAVES)


# --- Plaza -----------------------------------------------------------------------------------------------------------

def plaza():
    n, c, lot = 33, 16, 6
    p = Piece("boyacense/plaza", (n, 12, n))
    p.fill((0, n - 1), (1, 11), (0, n - 1), AIR)
    p.fill((0, n - 1), (0, 0), (0, n - 1), PAVING)
    # Caminos de laja que se cruzan en la pila
    for i in range(3, n - 3):
        for x, z in ((c, i), (i, c), (i, i), (i, n - 1 - i)):
            p.set(x, 0, z, KERB)
    p.walls((3, n - 4), (0, 0), (3, n - 4), KERB)
    # Pila de piedra
    p.fill((c - 3, c + 3), (0, 0), (c - 3, c + 3), BLOCKS)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if abs(dx) + abs(dz) > 4:
                continue
            edge = max(abs(dx), abs(dz)) == 3 or abs(dx) + abs(dz) == 4
            p.set(c + dx, 1, c + dz, BLOCKS if edge else "minecraft:water", **({} if edge else {"level": 0}))
    p.fill((c, c), (1, 2), (c, c), "minecraft:chiseled_stone_bricks")
    for dx, dz, facing in ((-1, 0, "east"), (1, 0, "west"), (0, -1, "south"), (0, 1, "north")):
        p.set(c + dx, 2, c + dz, "minecraft:stone_brick_stairs", **{**STAIR, "facing": facing, "half": "top"})
    p.set(c, 3, c, "minecraft:stone_brick_wall", north="none", south="none", east="none", west="none", up=True, waterlogged=False)
    p.lamp(c, 4, c)
    walnut(p, 8, 8)
    walnut(p, 24, 24)
    # Bancas alrededor de los nogales
    for x, z, facing in ((8, 11, "north"), (11, 8, "west"), (24, 21, "south"), (21, 24, "east")):
        for d in (-1, 0, 1):
            p.set(x + (d if z in (11, 21) else 0), 1, z + (0 if z in (11, 21) else d), "minecraft:spruce_stairs", **{**STAIR, "facing": facing})
    for x in (1, n - 2):
        for z in (1, n - 2):
            lamp_post(p, x, z)
    p.set(c, 1, c - 8, BLOCKS)
    p.set(c, 2, c - 8, "minecraft:bell", {"id": "minecraft:bell"}, attachment="floor", facing="north", powered=False)
    p.set(c, 1, c + 8, BLOCKS)
    p.set(c, 2, c + 8, "comerciocriollo:tablero_encargos", {"id": "comerciocriollo:tablero_encargos"}, facing="south")
    # Puesto de ruanas y puesto de comida caliente
    stall(p, 23, 7, "west", ("brown", "white"), "letrero_sombreros",
          (("minecraft:gray_carpet", {}), ("minecraft:brown_carpet", {})),
          (("minecraft:brown_wool", {}), ("minecraft:light_gray_wool", {})), "comerciocriollo:artesana")
    stall(p, 6, 23, "south", ("green", "white"), "letrero_fonda",
          ((P + "maceta_geranios", {}), ("minecraft:cake", {"bites": 0})),
          (("minecraft:hay_block", {"axis": "y"}), ("minecraft:barrel", {"facing": "up", "open": False})), "comerciocriollo:vendedor_ambulante")
    p.set(c - 9, 1, c, BLOCKS)
    p.set(c - 9, 2, c, "musicacriolla:pico", {"id": "musicacriolla:pico"}, facing="east", playing=False)
    p.spawn(c, 0, 5, VILLAGERS, KERB)
    p.spawn(3, 0, c + 4, "minecraft:village/common/iron_golem", KERB)
    p.spawn(c, 0, n - 6, "minecraft:village/common/cats", KERB)
    lots = {("north", lot): "iglesia", ("north", n - 1 - lot): "panaderia", ("south", lot): "alfareria",
            ("south", n - 1 - lot): "ruanas", ("east", lot): "taller", ("east", n - 1 - lot): "molino", ("west", n - 1 - lot): "tienda"}
    for side in ("north", "south", "west", "east"):
        for at in (lot, c, n - 1 - lot):
            x, z = {"north": (at, 0), "south": (at, n - 1), "west": (0, at), "east": (n - 1, at)}[side]
            if at == c:
                p.jigsaw(x, 1, z, side, MOD + "calle_ancha", MOD + "calle_ancha", MOD + "boyacense/salidas")
            else:
                p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", MOD + "boyacense/" + lots.get((side, at), "casas"))
    p.save()


# --- Alrededor de la plaza -------------------------------------------------------------------------------------------

def church():
    """Iglesia blanca de dos torres con zócalo, cornisas y portada de piedra. El clérigo tiene cama y altar."""
    p = Piece("boyacense/iglesia", (13, 18, 22), "verde", WALL, OLD_ROOF)
    c, front, back = 6, 2, 20
    p.fill((0, 12), (0, 0), (0, back), BLOCKS)
    p.fill((0, 12), (1, 17), (0, 1), AIR)
    p.fill((2, 10), (0, 0), (front + 1, back - 1), FLOOR)
    p.walls((1, 11), (1, 1), (front, back), BLOCKS)
    p.walls((1, 11), (2, 5), (front, back), WALL)
    p.fill((2, 10), (1, 5), (front + 1, back - 1), AIR)
    for z in range(front + 1, back + 2):
        for x in range(13):
            y = 5 + min(x, 12 - x)
            if x == c:
                p.set(x, y, z, OLD_ROOF)
            else:
                p.set(x, y, z, stairs_of(OLD_ROOF), **{**STAIR, "facing": "east" if x < c else "west"})
            if 1 <= x <= 11 and z == back:
                p.fill((x, x), (5, y - 1), (z, z), WALL)
            elif 2 <= x <= 10 and z < back:
                p.fill((x, x), (6, y - 1), (z, z), AIR)
    for x in (1, 11):
        for z in (6, 10, 14):
            p.fill((x, x), (3, 4), (z, z), "minecraft:yellow_stained_glass")
        for z in (8, 12, 16):  # Contrafuertes
            p.fill((x, x), (1, 5), (z, z), BLOCKS)
        p.fill((x, x), (1, 5), (back, back), BLOCKS)
    # Fachada con remate escalonado
    for x in range(3, 10):
        top = 6 + min(x, 12 - x)
        p.fill((x, x), (1, top), (front, front), WALL)
        p.set(x, top + 1, front, "minecraft:stone_brick_slab", type="bottom", waterlogged=False)
    p.fill((4, 8), (1, 4), (front, front), BLOCKS)
    p.fill((c - 1, c + 1), (6, 8), (front, front), BLOCKS)
    p.fill((c, c), (6, 8), (front, front), "minecraft:yellow_stained_glass")
    p.door(c, front)
    # Torres con campanas
    for lo in (0, 10):
        hi, mid = lo + 2, lo + 1
        p.fill((lo, hi), (1, 12), (1, 3), WALL)
        for y in (1, 2, 9, 12):  # Zócalo y cornisas; lo demás blanco, o parecería un castillo
            p.fill((lo, hi), (y, y), (1, 3), BLOCKS)
        for x, z in ((mid, 1), (mid, 2), (mid, 3), (lo, 2), (hi, 2)):
            p.fill((x, x), (10, 11), (z, z), AIR)
        p.set(mid, 11, 2, "minecraft:bell", {"id": "minecraft:bell"}, attachment="ceiling", facing="north", powered=False)
        p.window(mid, 3, 1, "north")
        p.window(mid, 7, 1, "north")
        pyramid(p, mid, 2, 13, 1, OLD_ROOF)
        p.lamp(mid, 15, 2)
    p.entrance(c, 0, STEP)
    # Bancas, retablo y cama del clérigo
    for z in (5, 7, 9, 11, 13):
        for x in (3, 4, 5, 7, 8, 9):
            p.set(x, 1, z, "minecraft:spruce_stairs", **{**STAIR, "facing": "north"})
    p.fill((c, c), (1, 1), (4, 15), "minecraft:green_carpet")
    p.fill((2, 10), (0, 0), (16, 19), BLOCKS)
    p.fill((4, 8), (1, 5), (back, back), "minecraft:yellow_terracotta")
    p.fill((c, c), (3, 4), (back, back), "minecraft:orange_stained_glass")
    p.set(c, 1, 18, "minecraft:brewing_stand", {"id": "minecraft:brewing_stand"}, has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)
    for x in (4, 8):
        p.set(x, 1, 18, "minecraft:chiseled_stone_bricks")
        p.lamp(x, 2, 18)
    p.bed(2, 1, 18, "green")
    p.chest(10, 1, 19, "west", "minecraft:chests/village/village_temple")
    for z in (8, 14):
        p.fill((2, 10), (6, 6), (z, z), POST, axis="x")
        p.lamp(c, 5, z, hanging=True)
    p.spawn(c, 0, 16, VILLAGERS, BLOCKS)
    p.save()


def bakery():
    """Panadería de amasijos: mostrador y mesas adentro, y atrás el horno de barro que calienta el solar."""
    p = shell("boyacense/panaderia", 11, 11, color="verde", roof=OLD_ROOF)
    p.set(3, 3, 0, P + "letrero_panaderia", facing="north")
    for x in (2, 3, 7, 8):
        p.set(x, 1, 6, "minecraft:spruce_slab", type="top", waterlogged=False)
    p.set(2, 2, 6, "minecraft:cake", bites=0)
    p.set(8, 2, 6, P + "maceta_margaritas", facing="north")
    p.set(1, 1, 8, "minecraft:smoker", {"id": "minecraft:smoker"}, facing="north", lit=False)
    barrel(p, 2, 1, 8, "north")
    p.set(3, 1, 8, "minecraft:hay_block", axis="x")
    p.entity(5, 1, 7, "comerciocriollo:panadera")
    for x, color in ((2, "roja"), (8, "azul")):
        p.set(x, 1, 3, "homestead:table")
        p.set(x, 1, 4, "homestead:silla_rimax_" + color, facing="north")
        p.set(x - 1 if x == 2 else x + 1, 1, 3, "homestead:silla_rimax_" + color, facing="east" if x == 2 else "west")
    p.bed(8, 1, 7, "green")
    p.bed(9, 1, 7, "green")
    beam_with_lamp(p, 4, 5)
    for x, side in ((0, "west"), (10, "east")):
        p.window(x, 2, 5, side)
    p.spawn(4, 0, 4, VILLAGERS, FLOOR)
    p.spawn(6, 0, 4, VILLAGERS, FLOOR)
    p.fill((5, 5), (1, 2), (9, 9), AIR)
    # Horno de barro en el solar
    yard(p, (11, 17))
    p.fill((3, 7), (0, 0), (11, 16), DIRT)
    dome(p, 5, 14, EARTH, 3)
    for x in (1, 2):
        p.fill((x, x), (1, 2 if x == 1 else 1), (13, 15), WOOD, axis="x")
    dry_walls(p)
    p.save()


def dome(p, cx, cz, block, height):
    """Horno de 5x5 en cúpula, con la boca al norte y humo arriba."""
    for y in range(1, height + 1):
        r = 2 if y < height else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) < 2 * r or r == 1:
                    p.set(cx + dx, y, cz + dz, block)
    p.fill((cx, cx), (1, 1), (cz - 1, cz), AIR)
    p.set(cx, 1, cz - 2, "minecraft:furnace", {"id": "minecraft:furnace"}, facing="north", lit=False)
    fire(p, cx, height + 1, cz)
    for side, (dx, dz) in SIDES.items():
        p.set(cx + dx, height + 1, cz + dz, "minecraft:spruce_trapdoor", facing=side, half="bottom", open=True, powered=False, waterlogged=False)


def pottery():
    """Alfarería de Ráquira: fachada de colores llena de vasijas, taller de barro y horno de ladrillo en el solar."""
    p = shell("boyacense/alfareria", 11, 10, color="rojo", roof=OLD_ROOF)
    # Cada tramo de la fachada, de un color
    for x, color in zip((1, 2, 3, 4, 6, 7, 8, 9), ("orange", "orange", "light_blue", "light_blue", "yellow", "yellow", "lime", "lime")):
        for y in (1, 3) if x in (3, 7) else (1, 2, 3):
            p.set(x, y, 1, f"minecraft:{color}_terracotta")
    p.set(5, 3, 1, "minecraft:magenta_terracotta")
    for x in (0, 2, 8, 10):
        pot(p, x, 1, 0)
    for x in (1, 9):
        p.set(x, 1, 0, WOOD, axis="y")
        pot(p, x, 2, 0)
    p.set(3, 1, 0, P + FLOWERS["rojo"], facing="north")
    # Estantes, torno y bultos de arcilla
    for z in (3, 4):
        p.set(1, 1, z, "minecraft:spruce_slab", type="top", waterlogged=False)
        pot(p, 1, 2, z, "east")
    p.set(9, 1, 3, "minecraft:stonecutter", facing="west")
    p.set(9, 1, 4, "homestead:chair", facing="north")
    p.fill((9, 9), (1, 2), (6, 6), "minecraft:clay")
    p.set(9, 1, 7, "minecraft:clay")
    p.set(8, 1, 7, "minecraft:terracotta")
    p.bed(1, 1, 6, "red")
    p.bed(2, 1, 6, "red")
    beam_with_lamp(p, 4, 4)
    p.spawn(4, 0, 4, VILLAGERS, FLOOR)
    p.spawn(6, 0, 4, VILLAGERS, FLOOR)
    p.door(5, 8)
    yard(p, (10, 17), DIRT)
    dome(p, 5, 14, BRICK, 4)
    for x, z in ((1, 12), (1, 14), (1, 16), (9, 12), (9, 14)):
        pot(p, x, 1, z)
    p.fill((9, 9), (1, 2), (16, 16), WOOD, axis="x")
    p.fill((8, 8), (1, 1), (16, 16), WOOD, axis="x")
    dry_walls(p)
    p.save()


def ruanas():
    """Taller de ruanas: telares, lana en bultos, ollas para teñir y tres ovejas en el solar."""
    p = shell("boyacense/ruanas", 11, 10, color="azul", wall=EARTH, roof=MAT)
    for x in (2, 8):
        p.set(x, 1, 4, "minecraft:loom", facing="north")
        p.set(x, 1, 3, "homestead:chair_spruce", facing="south")
    for x, colors in ((1, ("white", "brown")), (9, ("gray", "red"))):
        for z, color in zip((5, 6), colors):
            p.set(x, 1, z, f"minecraft:{color}_wool")
        p.set(x, 2, 5, f"minecraft:{colors[1]}_wool")
    for x, color in ((4, "gray"), (5, "brown"), (6, "white")):
        p.set(x, 1, 5, f"minecraft:{color}_carpet")
    p.bed(2, 1, 6, "blue")
    p.bed(8, 1, 6, "blue")
    beam_with_lamp(p, 4, 4)
    for x, side in ((0, "west"), (10, "east")):
        p.window(x, 2, 4, side)
    p.spawn(4, 0, 3, VILLAGERS, FLOOR)
    p.spawn(6, 0, 3, VILLAGERS, FLOOR)
    p.window(5, 2, 8, "south")
    yard(p, (10, 17))
    # Ruanas secándose en la cuerda
    for x in (2, 8):
        p.fill((x, x), (1, 2), (13, 13), "minecraft:spruce_fence")
    for x in (4, 6):  # Bajo la cuerda: si se pudieran subir a ellos, las ovejas saltarían el muro
        p.set(x, 1, 13, "minecraft:cauldron")
    for x, color in zip(range(3, 8), ("brown", "gray", "white", "black", "brown")):
        p.set(x, 2, 13, f"minecraft:{color}_wool")
    for x, z in ((5, 11), (7, 15), (5, 16)):
        p.entity(x, 1, z, "minecraft:sheep")
    for x, z in ((2, 15), (3, 15), (2, 14), (8, 11), (8, 12)):
        p.set(x, 0, z, "minecraft:hay_block", axis="x")
    p.set(5, 1, 17, "minecraft:spruce_fence_gate", facing="south", in_wall=True, open=False, powered=False)
    dry_walls(p)
    p.save()


def watermill():
    """Molino de trigo: casa de piedra con rueda de agua al costado. La puerta queda en el centro del lote."""
    p = shell("boyacense/molino", 9, 11, wall_h=4, color="amarillo", wall=BLOCKS, roof=OLD_ROOF)
    p.walls((0, 8), (3, 4), (1, 9), WALL)
    for x in (0, 8):
        for z in (1, 9):
            p.fill((x, x), (1, 4), (z, z), POST, axis="y")
    # Piedra de moler y costales
    p.fill((3, 5), (1, 1), (6, 8), ROCK)
    p.set(4, 2, 7, "minecraft:grindstone", face="floor", facing="east")
    p.fill((4, 4), (3, 4), (7, 7), WOOD, axis="y")
    p.fill((4, 7), (5, 5), (7, 7), WOOD, axis="x")
    for x, y, z in ((1, 1, 8), (1, 2, 8), (1, 1, 7), (2, 1, 8), (7, 1, 8)):
        p.set(x, y, z, "minecraft:hay_block", axis="y")
    p.bed(1, 1, 4, "yellow")
    p.bed(7, 1, 4, "yellow")
    p.set(7, 1, 2, "minecraft:composter", level=0)
    p.set(1, 1, 2, "homestead:table_spruce")
    p.set(1, 2, 2, "homestead:lampara", facing="south", lit=True)
    p.lamp(4, 4, 4, hanging=True)
    p.fill((1, 7), (5, 5), (4, 4), POST, axis="x")
    p.window(0, 2, 5, "west")
    for x in (3, 5):
        p.spawn(x, 0, 3, VILLAGERS, FLOOR)
    move(p, 2, (13, 12, 13))
    # Canal y rueda en x = 11, pegados a la casa
    p.fill((11, 12), (0, 0), (0, 12), ROCK)
    p.fill((11, 12), (1, 11), (0, 12), AIR)
    p.fill((12, 12), (1, 1), (0, 12), ROCK)
    p.fill((11, 11), (1, 1), (1, 11), "minecraft:water", level=0)
    for x, z in ((11, 0), (11, 12), (10, 0), (10, 10), (10, 11), (10, 12)):
        p.set(x, 0, z, ROCK)
        p.set(x, 1, z, ROCK)
    cy, cz = 5, 6
    for dy in range(-4, 5):
        for dz in range(-4, 5):
            d = dy * dy + dz * dz
            if 11 <= d <= 19:
                p.set(11, cy + dy, cz + dz, "minecraft:spruce_planks")
            elif d and (dy == 0 or dz == 0):
                p.set(11, cy + dy, cz + dz, WOOD, axis="y" if dz == 0 else "z")
    p.fill((9, 12), (cy, cy), (cz, cz), "minecraft:stripped_spruce_log", axis="x")
    p.fill((0, 1), (0, 0), (0, 12), GRASS, snowy=False)
    p.fill((0, 1), (1, 3), (0, 12), AIR)
    for z in (3, 4, 5):
        p.set(1, 1, z, "minecraft:hay_block", axis="z")
    p.set(1, 2, 4, "minecraft:hay_block", axis="z")
    p.save()


# --- Casas y solares -------------------------------------------------------------------------------------------------

def farmhouse(job, color, roof):
    """Casa campesina de adobe sobre piedra, con fogón y chimenea, leña al lado y el puesto de trabajo de un oficio."""
    p = shell("boyacense/casa_" + job, 9, 10, color=color, wall=EARTH, roof=roof, extra=2)
    p.walls((0, 8), (0, 1), (1, 8), ROCK)
    p.fill((4, 4), (0, 0), (1, 1), FLOOR)
    p.door(4, 1)
    for x in (0, 8):
        for z in (1, 8):
            p.fill((x, x), (1, 3), (z, z), POST, axis="y")
        p.window(x, 2, 4, "west" if x == 0 else "east")
    beam_with_lamp(p, 4, 4)
    p.bed(1, 1, 6, COLORS[color])
    p.bed(2, 1, 6, COLORS[color])
    chimney(p, 7, 6, 9)
    p.chest(4, 1, 7, "north", CHEST)
    block, props = JOBS[job]
    p.set(7, 1, 2, block, **props)
    p.set(1, 1, 2, "homestead:table_spruce")
    p.set(1, 1, 3, "homestead:chair_spruce", facing="north")
    p.set(1, 2, 2, "homestead:lampara", facing="south", lit=True)
    p.set(5, 1, 7, "homestead:mecedora", facing="north")
    p.fill((3, 5), (1, 1), (4, 4), f"minecraft:{COLORS[color]}_carpet")
    for x in (0, 8):  # Leña bajo el alero
        p.fill((x, x), (0, 0), (0, 0), ROCK)
        p.fill((x, x), (1, 2 if x else 1), (0, 0), WOOD, axis="z")
    for x in (3, 5):
        p.spawn(x, 0, 3, VILLAGERS, FLOOR)
    return p


def potato_field():
    """Papal cercado de piedra, con acequias tapadas, remolacha y un espantapájaros."""
    p = Piece("boyacense/papal", (11, 5, 13), "verde")
    p.fill((0, 10), (0, 0), (0, 12), GRASS, snowy=False)
    p.fill((0, 10), (1, 4), (0, 12), AIR)
    p.walls((0, 10), (1, 1), (0, 12), DRY_WALL)
    for z in range(3, 11):
        for x in (1, 2, 4, 6, 8, 9):
            p.set(x, 0, z, "minecraft:farmland", moisture=7)
            p.set(x, 1, z, *(("minecraft:beetroots",) if x == 6 else ("minecraft:potatoes",)), age=(x + z) % 4 if x == 6 else (x + 2 * z) % 8)
        for x in (3, 7):
            p.set(x, 0, z, "minecraft:stone_brick_slab", type="bottom", waterlogged=True)
        p.set(5, 0, z, "minecraft:dirt_path")
    p.set(5, 1, 7, "minecraft:spruce_fence")
    p.set(5, 2, 7, "minecraft:hay_block", axis="y")
    p.set(5, 3, 7, "minecraft:carved_pumpkin", facing="north")
    p.set(8, 1, 1, "minecraft:composter", level=0)
    barrel(p, 2, 1, 1)
    for x in (0, 10):
        for z in (0, 12):
            p.set(x, 1, z, BLOCKS)
            p.lamp(x, 2, z)
    p.spawn(5, 0, 1, VILLAGERS, GRASS)
    p.entrance(5, 1, "minecraft:spruce_fence_gate[facing=south,in_wall=true,open=false,powered=false]")
    dry_walls(p)
    return p


def sheepfold():
    """Aprisco: corral de piedra con cuatro ovejas y un cobertizo de paja."""
    p = Piece("boyacense/aprisco", (11, 7, 12))
    p.fill((0, 10), (0, 0), (0, 11), GRASS, snowy=False)
    p.fill((0, 10), (1, 6), (0, 11), AIR)
    p.walls((0, 10), (1, 1), (0, 11), DRY_WALL)
    p.fill((1, 9), (0, 0), (7, 10), DIRT)
    for x in (0, 5, 10):
        for z in (7, 11):
            p.fill((x, x), (1, 3 if z == 7 else 4), (z, z), WOOD, axis="y")
    p.fill((0, 10), (1, 3), (11, 11), "minecraft:spruce_planks")
    for i, z in enumerate((7, 8, 9, 10, 11)):
        half = i % 2
        p.fill((0, 10), (4 + i // 2, 4 + i // 2), (z, z), MAT + "_slab", type="top" if half else "bottom", waterlogged=False)
    # Paja y bebedero a ras del piso: subidas a cualquier bloque, las ovejas saltarían el muro
    for x, z in ((1, 10), (2, 10), (3, 10), (2, 9), (4, 8), (6, 9), (7, 10)):
        p.set(x, 0, z, "minecraft:hay_block", axis="x")
    p.fill((9, 9), (0, 0), (8, 10), "minecraft:stone_brick_slab", type="bottom", waterlogged=True)
    p.lamp(5, 3, 8, hanging=True)
    for x, z in ((3, 4), (7, 3), (4, 8), (7, 8)):
        p.entity(x, 1, z, "minecraft:sheep")
    p.entrance(5, 1, "minecraft:spruce_fence_gate[facing=south,in_wall=true,open=false,powered=false]")
    dry_walls(p)
    return p


def tejo_court():
    """Cancha de tejo: calle de tierra pisada con ramada para lanzar, bancas, mesa de rana y, al fondo, el cajón de greda.
    Los juegos y lo que trae el baúl son de juegoscriollos; sin ese mod queda la calle con su paredón."""
    p = Piece("boyacense/cancha_tejo", (9, 7, 15))
    p.fill((0, 8), (0, 0), (0, 14), GRASS, snowy=False)
    p.fill((0, 8), (1, 6), (0, 14), AIR)
    p.walls((0, 8), (1, 1), (0, 14), DRY_WALL)
    p.fill((2, 6), (0, 0), (1, 13), DIRT)
    p.fill((3, 5), (0, 0), (3, 3), "minecraft:spruce_planks")  # Línea de lanzamiento, a 10 bloques del bocín
    # Ramada de lanzadores, abierta hacia la cancha
    for x in (0, 8):
        for z in (0, 4):
            p.fill((x, x), (1, 3), (z, z), WOOD, axis="y")
    p.fill((0, 8), (4, 4), (0, 4), MAT + "_slab", type="bottom", waterlogged=False)
    p.lamp(2, 3, 2, hanging=True)
    p.lamp(6, 3, 2, hanging=True)
    # Paredón y alero que cuidan el cajón
    p.fill((2, 6), (1, 3), (14, 14), "minecraft:spruce_planks")
    for x in (1, 7):
        p.fill((x, x), (1, 3), (14, 14), WOOD, axis="y")
    p.fill((1, 7), (4, 4), (12, 14), MAT + "_slab", type="bottom", waterlogged=False)
    p.lamp(2, 3, 13, hanging=True)
    p.lamp(6, 3, 13, hanging=True)
    for y, half in ((1, "lower"), (2, "upper")):
        for column, x in enumerate((5, 4, 3)):  # Vista de frente, desde el norte, la izquierda queda al oriente
            center = column == 1 and half == "lower"
            p.set(x, y, 13, "juegoscriollos:cancha_tejo", {"id": "juegoscriollos:cancha_tejo", "Mechas": 15} if center else None,
                  facing="north", half=half, column=column)
    for z in (6, 7, 9, 10):
        p.set(7, 1, z, "minecraft:spruce_stairs", **{**STAIR, "facing": "east"})
    for z in (5, 6):
        p.set(1, 1, z, "minecraft:spruce_stairs", **{**STAIR, "facing": "west"})
    # Mesa de rana, con sitio para tirar desde las bancas
    p.fill((1, 1), (0, 0), (7, 11), DIRT)
    p.rana(1, 1, 12)
    p.chest(7, 1, 2, "west", "juegoscriollos:chests/cancha_tejo")
    barrel(p, 1, 1, 1)
    barrel(p, 1, 1, 2, "east")
    barrel(p, 1, 2, 1, "east")
    p.entrance(4, 1, "minecraft:spruce_fence_gate[facing=south,in_wall=true,open=true,powered=false]")
    dry_walls(p)
    return p


def build():
    plaza()
    church()
    bakery()
    pottery()
    ruanas()
    watermill()
    shop("boyacense/tienda", roof=OLD_ROOF)
    workshop("boyacense/taller", wall=EARTH, roof=OLD_ROOF)
    colors = list(COLORS)
    for i, job in enumerate(JOBS):
        farmhouse(job, colors[i % 4], (OLD_ROOF, MAT)[i % 2]).save()
    for color in colors:  # Casonas blancas: el balcón es verde o de madera
        balcony_house("boyacense/casona_" + color, color, "verde" if color in ("verde", "rojo") else "amarillo", OLD_ROOF)
    potato_field().save()
    sheepfold().save()
    tejo_court().save()
    streets("boyacense", KERB, PAVING, "calle_piedra", lamp_post)

    for name in ("plaza", "iglesia", "panaderia", "alfareria", "ruanas", "molino", "taller", "tienda"):
        pool("boyacense/" + name, [("boyacense/" + name, 1)])
    pool("boyacense/casas", [("boyacense/casa_" + job, 2) for job in JOBS] + [("boyacense/casona_" + c, 3) for c in colors]
         + [("boyacense/papal", 6), ("boyacense/aprisco", 4), ("boyacense/cancha_tejo", 2)])
    dump(DATA / "tags/worldgen/biome/has_structure/pueblo_boyacense.json", {"values": ["minecraft:" + b for b in BIOMES]})
