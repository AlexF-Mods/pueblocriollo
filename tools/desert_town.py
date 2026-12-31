"""Pueblo del desierto, inspirado en La Guajira: ranchos de barro y yotojoro (madera de cactus seco) con enramada y
chinchorros, molino de viento con jagüey, tejedoras, casa del palabrero, comedor, corral de chivos y salinas.

Lo llama build_town.py. Las piezas quedan en structure/desierto. El barro prensado y la arenisca cortada son la calle:
no deben quedar a la vista encima de nada más, o TownStreets los tomaría por calle.
"""
from build_town import (BASES, DATA, JOBS, MOD, P, WALL, COLORS, Piece, dump, pool, shop, stairs_of, stall, workshop)
from coffee_town import AIR, LEAVES, MAT, STAIR, STAIR_JSON, streets

MUD, KERB = "minecraft:packed_mud", "minecraft:cut_sandstone"
SAND, SMOOTH, DIRT = "minecraft:sand", "minecraft:smooth_sandstone", "minecraft:coarse_dirt"
# Yotojoro: el corazón seco del cardón. Pardo en horcones y vigas, más claro en las paredes de vara
YOTO, SLATS = "minecraft:stripped_spruce_log", "minecraft:stripped_oak_log"
YOTO_BOARD, YOTO_FENCE = "minecraft:spruce_planks", "minecraft:spruce_fence"
# Franja pintada al pie de las paredes
BAND = {"azul": "blue_concrete", "rojo": "red_terracotta", "amarillo": "yellow_terracotta", "verde": "green_terracotta"}
STEP = "minecraft:smooth_sandstone_stairs" + STAIR_JSON
VILLAGERS = "minecraft:village/desert/villagers"
MOCHILA, CHEST = "comerciocriollo:mochila_wayuu", "minecraft:chests/village/village_desert_house"


# --- Partes ----------------------------------------------------------------------------------------------------------

def lamp_post(p, x, z, _color=None):
    p.fill((x, x), (1, 2), (z, z), YOTO, axis="y")
    p.lamp(x, 3, z)


def hammock(p, x, y, z):
    p.set(x, y, z, "homestead:hamaca", facing="east", part="foot")
    p.set(x + 1, y, z, "homestead:hamaca", facing="east", part="head")


def campfire(p, x, y, z, pot=True):
    p.set(x, y, z, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    if pot:
        p.set(x, y + 1, z, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)


def barrel(p, x, y, z, facing="up"):
    p.set(x, y, z, "minecraft:barrel", {"id": "minecraft:barrel"}, facing=facing, open=False)


def shade(p, xs, zs, y, posts):
    """Enramada: techo plano y delgado de estera a la altura y + 1, sobre vigas y horcones de yotojoro."""
    p.fill(xs, (y + 1, y + 1), zs, MAT + "_slab", type="bottom", waterlogged=False)
    for x in range(xs[0], xs[1] + 1):
        for z in zs:
            p.set(x, y, z, YOTO, axis="x")
    for x, z in posts:
        p.fill((x, x), (1, y), (z, z), YOTO, axis="y")


def cactus_garden(p, cx, cz, height):
    """Arenal de 5x5 con un cardón florecido. El cactus se rompe si toca un bloque, así que va solo en el centro."""
    p.walls((cx - 2, cx + 2), (1, 1), (cz - 2, cz + 2), "minecraft:red_sandstone_slab")
    p.fill((cx - 1, cx + 1), (0, 0), (cz - 1, cz + 1), SAND)
    p.fill((cx, cx), (1, height), (cz, cz), "minecraft:cactus", age=0)
    p.set(cx, height + 1, cz, "minecraft:cactus_flower")
    for dx, dz in ((-1, 1), (1, -1)):
        p.set(cx + dx, 1, cz + dz, "minecraft:dead_bush")
    p.set(cx + 1, 1, cz + 1, "minecraft:short_dry_grass")


def divi_divi(p, x, z):
    """Dividivi: el alisio lo dobla y toda la copa queda hacia el occidente."""
    p.walls((x - 2, x + 2), (1, 1), (z - 2, z + 2), "minecraft:red_sandstone_slab")
    p.fill((x - 1, x + 1), (0, 0), (z - 1, z + 1), DIRT)
    p.fill((x, x), (1, 3), (z, z), "minecraft:acacia_log", axis="y")
    p.set(x - 1, 4, z, "minecraft:acacia_log", axis="y")
    p.set(x - 2, 5, z, "minecraft:acacia_log", axis="x")
    p.set(x - 3, 5, z, "minecraft:acacia_log", axis="x")
    for dx, half in zip(range(-7, 1), (0, 1, 2, 2, 2, 1, 1, 0)):
        p.fill((x + dx, x + dx), (6, 6), (z - half, z + half), "minecraft:acacia_leaves", **LEAVES)
        if half == 2:
            p.fill((x + dx, x + dx), (7, 7), (z - 1, z + 1), "minecraft:acacia_leaves", **LEAVES)


def side_gable(p, xs, zs, y, walls):
    """Techo de estera a dos aguas que cae hacia los lados; walls son las z donde se cierra el triángulo."""
    left, right = xs
    mid = (left + right) // 2
    for z in range(zs[0], zs[1] + 1):
        for step in range(mid - left):
            for x, facing in ((left + step, "east"), (right - step, "west")):
                p.set(x, y + step, z, stairs_of(MAT), **{**STAIR, "facing": facing})
                if z in walls:
                    p.fill((x, x), (y + 1, y + step - 1), (z, z), p.wall)
                elif walls[0] < z < walls[1]:
                    p.fill((x, x), (y + 1, y + step - 1), (z, z), AIR)
        top = y + mid - left
        p.set(mid, top, z, MAT)
        if z in walls or walls[0] < z < walls[1]:
            p.fill((mid, mid), (y + 1, top - 1), (z, z), p.wall if z in walls else AIR)


def ranch(name, w, front, depth, color, wall=MUD):
    """Rancho: enramada en z = 0..front-1 y detrás un cuarto cerrado de `depth` bloques con la puerta al centro."""
    back, mid = front + depth - 1, w // 2
    p = Piece("desierto/" + name, (w, 5 + mid, back + 2), color, wall, MAT)
    p.fill((0, w - 1), (0, 0), (0, back), SMOOTH)
    p.fill((0, w - 1), (1, 3), (0, back + 1), AIR)
    p.walls((1, w - 2), (1, 3), (front, back), wall)
    p.walls((1, w - 2), (1, 1), (front, back), "minecraft:" + BAND[color])
    p.fill((2, w - 3), (1, 3), (front + 1, back - 1), AIR)
    p.fill((2, w - 3), (0, 0), (front + 1, back - 1), YOTO_BOARD)
    side_gable(p, (0, w - 1), (front, back + 1), 3, (front, back))
    for x in (1, w - 2):
        for z in (front, back):
            p.fill((x, x), (1, 3), (z, z), YOTO, axis="y")
    shade(p, (0, w - 1), (0, front - 1), 3, [(x, z) for x in (0, w - 1) for z in (0, front - 1)])
    p.door(mid, front)
    for x in (mid - 2, mid + 2):
        p.window(x, 2, front, "north")
    p.fill((2, w - 3), (4, 4), (front + 3, front + 3), YOTO, axis="x")
    p.lamp(mid, 3, front + 3, hanging=True)
    p.set(mid, 3, 1, YOTO, axis="x")
    p.lamp(mid, 2, 1, hanging=True)
    p.entrance(mid, 0, STEP)
    return p


# --- Plaza -----------------------------------------------------------------------------------------------------------

def plaza():
    n, c, lot = 33, 16, 6
    p = Piece("desierto/plaza", (n, 12, n))
    p.fill((0, n - 1), (1, 11), (0, n - 1), AIR)
    p.fill((0, n - 1), (0, 0), (0, n - 1), MUD)
    # Kanasü: rombos de los tejidos wayuu alrededor de la enramada
    rings = {9: "red", 10: "black", 12: "orange", 13: "red", 15: "black"}
    for x in range(4, n - 4):
        for z in range(4, n - 4):
            ring = rings.get(abs(x - c) + abs(z - c))
            if ring:
                p.set(x, 0, z, f"minecraft:{ring}_terracotta")
    # Enramada grande con chinchorros, fogón y quien vende
    p.fill((c - 4, c + 4), (0, 0), (c - 4, c + 4), SMOOTH)
    shade(p, (c - 4, c + 4), (c - 4, c + 4), 4, [(x, z) for x in (c - 4, c, c + 4) for z in (c - 4, c + 4) if x != c or z > c])
    for z in range(c - 3, c + 4):
        for x in (c - 4, c + 4):
            p.set(x, 4, z, YOTO, axis="z")
    p.fill((c - 3, c + 3), (4, 4), (c, c), YOTO, axis="x")
    p.lamp(c, 3, c, hanging=True)
    hammock(p, c - 3, 1, c - 2)
    hammock(p, c + 2, 1, c - 2)
    for dx in (-1, 1):
        p.set(c + dx, 1, c + 2, YOTO, axis="y")
    p.set(c - 1, 2, c + 2, "minecraft:melon")
    p.set(c + 1, 2, c + 2, MOCHILA, facing="north")
    campfire(p, c, 1, c + 2)
    p.entity(c, 1, c + 1, "comerciocriollo:vendedor_ambulante", Variant=0)
    cactus_garden(p, 9, 9, 5)
    cactus_garden(p, 23, 23, 4)
    divi_divi(p, 24, 8)
    divi_divi(p, 9, 24)
    for x in (1, n - 2):
        for z in (1, n - 2):
            lamp_post(p, x, z)
    # Campana y tablero de encargos
    p.set(c, 1, c - 7, "minecraft:chiseled_red_sandstone")
    p.set(c, 2, c - 7, "minecraft:bell", {"id": "minecraft:bell"}, attachment="floor", facing="north", powered=False)
    p.set(c, 1, c + 7, "minecraft:chiseled_red_sandstone")
    p.set(c, 2, c + 7, "comerciocriollo:tablero_encargos", {"id": "comerciocriollo:tablero_encargos"}, facing="south")
    # Puesto de mochilas
    stall(p, c + 7, c - 2, "west", ("red", "orange"), "letrero_sombreros",
          ((MOCHILA, {"facing": "west"}), (MOCHILA, {"facing": "west"})),
          (("minecraft:red_wool", {}), ("minecraft:yellow_wool", {})), "comerciocriollo:artesana")
    p.set(c - 8, 1, c, SMOOTH)
    p.set(c - 8, 2, c, "musicacriolla:pico", {"id": "musicacriolla:pico"}, facing="east", playing=False)
    for z, color in ((c - 2, "roja"), (c + 2, "azul")):
        p.set(c - 6, 1, z, "homestead:silla_rimax_" + color, facing="west")
    p.spawn(c, 0, 6, VILLAGERS, MUD)
    p.spawn(3, 0, c + 4, "minecraft:village/common/iron_golem", MUD)
    p.spawn(c, 0, n - 6, "minecraft:village/common/cats", MUD)
    lots = {("north", lot): "molino", ("north", n - 1 - lot): "tejedoras", ("south", lot): "palabrero",
            ("south", n - 1 - lot): "comedor", ("east", lot): "taller", ("west", n - 1 - lot): "tienda"}
    for side in ("north", "south", "west", "east"):
        for at in (lot, c, n - 1 - lot):
            x, z = {"north": (at, 0), "south": (at, n - 1), "west": (0, at), "east": (n - 1, at)}[side]
            if at == c:
                p.jigsaw(x, 1, z, side, MOD + "calle_ancha", MOD + "calle_ancha", MOD + "desierto/salidas")
            else:
                p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", MOD + "desierto/" + lots.get((side, at), "casas"))
    p.save()


# --- Alrededor de la plaza -------------------------------------------------------------------------------------------

def windmill():
    """Molino de viento de aspas que saca agua para el jagüey. Es la señal del pueblo: se ve de lejos."""
    p = Piece("desierto/molino", (11, 23, 13))
    c, hub = 5, 18
    p.fill((0, 10), (0, 0), (0, 12), SMOOTH)
    p.fill((0, 10), (1, 22), (0, 12), AIR)

    def bars(x, y, z, *sides):
        p.set(x, y, z, "minecraft:iron_bars", **{s: s in sides for s in ("north", "south", "east", "west")}, waterlogged=False)
    # Torre de hierro que se angosta hacia arriba
    for half, low, high in ((3, 1, 5), (2, 6, 10), (1, 11, 16)):
        lo, hi = c - half, c + half
        for y in range(low, high + 1):
            ring = y == high
            for x, z, sides in ((lo, lo, ("east", "south")), (hi, lo, ("west", "south")), (lo, hi, ("east", "north")), (hi, hi, ("west", "north"))):
                bars(x, y, z, *(sides if ring else ()))
            for i in range(lo + 1, hi) if ring else ():
                bars(i, y, lo, "east", "west")
                bars(i, y, hi, "east", "west")
                bars(lo, y, i, "north", "south")
                bars(hi, y, i, "north", "south")
    p.fill((c - 1, c + 1), (17, 17), (c - 1, c + 1), YOTO_BOARD)
    p.fill((c, c), (1, 16), (c, c), "minecraft:iron_chain", axis="y", waterlogged=False)
    # Rueda de aspas mirando a la calle y cola roja atrás
    p.fill((c, c), (hub, hub), (c - 2, c + 2), "minecraft:iron_block")
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            spoke = not dx or not dy or abs(dx) == abs(dy)
            if 0 < dx * dx + dy * dy <= 17 and (spoke or dx * dx + dy * dy >= 9):
                p.set(c + dx, hub + dy, c - 2, "minecraft:pale_oak_trapdoor" if spoke else "minecraft:iron_trapdoor",
                      facing="north", half="bottom", open=True, powered=False, waterlogged=False)
    for z in range(c + 3, c + 6):
        p.fill((c, c), (hub, hub + (z > c + 3)), (z, z), "minecraft:mangrove_trapdoor", facing="east", half="bottom",
               open=True, powered=False, waterlogged=False)
    # Jagüey: el agua queda encerrada por el borde
    p.walls((1, 9), (1, 1), (8, 12), "minecraft:red_sandstone")
    p.fill((2, 8), (1, 1), (9, 11), "minecraft:water", level=0)
    p.set(c, 1, c, "minecraft:red_sandstone")
    p.fill((c, c), (1, 1), (6, 7), "minecraft:red_sandstone_wall", north="low", south="low", up=True, waterlogged=False)
    for x in (1, 9):
        p.set(x, 1, 5, "minecraft:water_cauldron", level=3)
        p.lamp(x, 2, 12)
    p.entity(2, 1, 6, "minecraft:goat")
    p.entity(8, 1, 6, "minecraft:goat")
    p.spawn(c, 0, 3, VILLAGERS, SMOOTH)
    p.entrance(c, 0, STEP)
    p.save()


def weavers():
    """Enramada de las tejedoras: telares, mochilas terminadas, un chinchorro a medio tejer y su cuarto atrás."""
    p = ranch("tejedoras", 11, 6, 6, "rojo")
    for x in (2, 8):
        p.set(x, 1, 4, "minecraft:loom", facing="north")
        p.set(x, 1, 3, "homestead:silla_rimax_blanca", facing="south")
    for x, color in ((0, "red"), (10, "yellow")):
        for z in (2, 3):
            p.set(x, 1, z, f"minecraft:{color}_wool")
        p.set(x, 2, 2, MOCHILA, facing="east" if x == 0 else "west")
        p.set(x, 2, 3, f"minecraft:{'orange' if x == 0 else 'black'}_carpet")
    p.set(1, 1, 0, "minecraft:magenta_wool")
    p.set(1, 2, 0, MOCHILA, facing="north")
    p.set(9, 1, 0, "minecraft:blue_wool")
    p.set(9, 2, 0, MOCHILA, facing="north")
    hammock(p, 7, 1, 1)
    p.bed(2, 1, 9, "red")
    p.bed(8, 1, 9, "orange")
    p.chest(5, 1, 10, "north", "minecraft:chests/village/village_shepherd")
    p.spawn(4, 0, 9, VILLAGERS, YOTO_BOARD)
    p.save()


def council():
    """Casa del palabrero, donde se arreglan los pleitos hablando: asientos en rueda, fogón y su cuarto atrás."""
    p = ranch("palabrero", 11, 8, 6, "amarillo")
    p.fill((3, 7), (0, 0), (2, 6), "minecraft:red_terracotta")
    p.fill((4, 6), (0, 0), (3, 5), "minecraft:orange_terracotta")
    campfire(p, 5, 1, 4, pot=False)
    for x, z, facing in ((3, 3, "west"), (3, 5, "west"), (7, 3, "east"), (7, 5, "east"), (4, 6, "south"), (6, 6, "south")):
        p.set(x, 1, z, "minecraft:spruce_stairs", **{**STAIR, "facing": facing})
    hammock(p, 1, 1, 1)
    hammock(p, 8, 1, 1)
    p.set(9, 1, 6, "minecraft:lectern", facing="west", has_book=False, powered=False)
    p.set(8, 1, 9, "minecraft:brewing_stand", {"id": "minecraft:brewing_stand"}, has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)
    p.bed(2, 1, 11, "yellow")
    p.bed(8, 1, 11, "yellow")
    p.set(2, 1, 9, "homestead:table")
    p.chest(5, 1, 12, "north", CHEST)
    p.spawn(4, 0, 11, VILLAGERS, YOTO_BOARD)
    p.spawn(6, 0, 11, VILLAGERS, YOTO_BOARD)
    p.save()


def diner():
    """Comedor: chivo guisado en olla de barro, mesas a la sombra y cocina atrás."""
    p = ranch("comedor", 11, 7, 6, "azul", SLATS)
    for x, z, color in ((2, 2, "roja"), (8, 2, "azul"), (2, 5, "blanca")):
        p.set(x, 1, z, "homestead:table_acacia")
        p.set(x - 1, 1, z, "homestead:silla_rimax_" + color, facing="east")
        p.set(x + 1, 1, z, "homestead:silla_rimax_" + color, facing="west")
    campfire(p, 8, 1, 5)
    barrel(p, 9, 1, 5)
    p.set(4, 2, 0, P + "letrero_fonda", facing="north")
    p.set(2, 1, 8, "minecraft:smoker", {"id": "minecraft:smoker"}, facing="south", lit=False)
    p.tall(8, 1, 8, "homestead:nevera", "west")
    p.bed(2, 1, 10, "blue")
    p.bed(8, 1, 10, "blue")
    barrel(p, 5, 1, 11, "north")
    p.spawn(4, 0, 10, VILLAGERS, YOTO_BOARD)
    p.save()


# --- Casas y solares -------------------------------------------------------------------------------------------------

def family_ranch(job, color, wall, mirrored):
    """Rancho de una familia, con chinchorros en la enramada y el puesto de trabajo de un oficio."""
    p = ranch("rancho_" + job, 9, 5, 7, color, wall)
    left, right = (6, 1) if mirrored else (1, 6)
    hammock(p, left, 1, 2)
    p.set(right, 1, 3, "homestead:mecedora", facing="north")
    p.set(8 if mirrored else 0, 1, 3, "minecraft:decorated_pot", {"id": "minecraft:decorated_pot"}, facing="north", cracked=False, waterlogged=False)
    p.set(right + 1, 1, 0, YOTO, axis="y")
    p.set(right + 1, 2, 0, MOCHILA, facing="north")
    for x, side in ((1, "west"), (7, "east")):
        p.window(x, 2, 8, side)
    p.bed(2, 1, 9, COLORS[color])
    p.bed(6, 1, 9, COLORS[color])
    p.chest(4, 1, 10, "north", CHEST)
    block, props = JOBS[job]
    p.set(6, 1, 6, block, **props)
    p.set(2, 1, 6, "homestead:table")
    p.set(2, 2, 6, "homestead:lampara", facing="south", lit=True)
    for x in (3, 4, 5):
        p.set(x, 1, 7, f"minecraft:{('red', 'orange', 'black')[x - 3]}_carpet")
    for x in (3, 5):
        p.spawn(x, 0, 8, VILLAGERS, YOTO_BOARD)
    return p


def flat_house(color):
    """Casa encalada de techo plano, como las del cabo, con pretil, tanque de agua arriba y porche de yotojoro."""
    p = Piece("desierto/cabo_" + color, (9, 8, 11), color, WALL, SMOOTH)
    front, back = 3, 10
    p.fill((0, 8), (0, 0), (0, back), SMOOTH)
    p.fill((0, 8), (1, 7), (0, back), AIR)
    p.walls((0, 8), (1, 1), (front, back), P + BASES[color])
    p.walls((0, 8), (2, 5), (front, back), WALL)
    p.fill((1, 7), (4, 4), (front + 1, back - 1), SMOOTH)
    p.walls((0, 8), (4, 4), (front, back), "minecraft:" + BAND[color])
    for x in (2, 4, 6):  # Puntas de las vigas
        p.set(x, 3, back, YOTO, axis="z")
    shade(p, (0, 8), (0, front - 1), 2, [(0, 0), (8, 0)])
    p.door(4, front)
    for x in (2, 6):
        p.window(x, 2, front, "north")
    for x, side in ((0, "west"), (8, "east")):
        p.window(x, 2, 6, side)
    p.fill((6, 6), (5, 6), (7, 7), "minecraft:black_concrete")
    p.set(6, 7, 7, "minecraft:polished_blackstone_slab", type="bottom", waterlogged=False)
    hammock(p, 1, 1, 1)
    p.set(6, 1, 1, "homestead:mecedora", facing="north")
    p.bed(1, 1, 8, COLORS[color])
    p.bed(7, 1, 8, COLORS[color])
    p.lamp(4, 3, 6, hanging=True)
    p.set(1, 1, 4, "homestead:table_acacia")
    p.set(1, 1, 5, "homestead:chair_acacia", facing="north")
    p.tall(7, 1, 4, "homestead:nevera", "west")
    p.set(7, 1, 6, "homestead:drawer", facing="west")
    p.set(7, 2, 6, "homestead:televisor", facing="west", lit=False)
    p.chest(4, 1, 9, "north", CHEST)
    for x in (3, 5):
        p.spawn(x, 0, 7, VILLAGERS, SMOOTH)
    p.entrance(4, 0, STEP)
    p.save()


def goat_pen():
    """Corral de chivos. Va cerrado hasta arriba porque los chivos saltan por encima de cualquier cerca."""
    p = Piece("desierto/corral", (11, 6, 12))
    p.fill((0, 10), (0, 0), (0, 11), DIRT)
    p.fill((0, 10), (1, 5), (0, 11), AIR)
    p.walls((0, 10), (1, 2), (2, 11), YOTO_FENCE)
    p.walls((0, 10), (3, 3), (2, 11), YOTO_BOARD)
    for x in range(1, 10):
        p.fill((x, x), (3, 3), (3, 10), YOTO if x % 2 else YOTO_FENCE, **({"axis": "z"} if x % 2 else {}))
    p.fill((0, 10), (4, 4), (7, 11), MAT)
    for x in (0, 5, 10):
        for z in (2, 11):
            p.fill((x, x), (1, 3), (z, z), YOTO, axis="y")
    p.set(4, 1, 2, "minecraft:spruce_fence_gate", facing="south", in_wall=False, open=False, powered=False)
    p.set(1, 1, 10, "minecraft:hay_block", axis="x")
    p.set(2, 1, 10, "minecraft:hay_block", axis="x")
    p.set(9, 1, 10, "minecraft:water_cauldron", level=3)
    for x, z in ((3, 6), (6, 8), (7, 5)):
        p.entity(x, 1, z, "minecraft:goat")
    p.lamp(5, 4, 2)
    p.entrance(5, 1, AIR)
    return p


def salt_flat():
    """Salinas: cuatro charcas rosadas y montones de sal. El piso va en y = 1 y el fondo de las charcas en y = 0."""
    p = Piece("desierto/salina", (13, 6, 13))
    p.fill((0, 12), (0, 1), (0, 12), "minecraft:calcite")
    p.fill((0, 12), (2, 5), (0, 12), AIR)
    for x in (1, 7):
        for z, tint in ((3, "pink"), (8, "magenta") if x == 1 else (8, "pink")):
            p.fill((x, x + 4), (0, 0), (z, z + 3), f"minecraft:{tint}_concrete")
            p.fill((x, x + 4), (1, 1), (z, z + 3), "minecraft:water", level=0)
    for cx, height in ((2, 2), (10, 3)):
        for y in range(height):
            r = max(height - 2 - y, 0)
            p.fill((cx - r, cx + r), (2 + y, 2 + y), (1 - min(r, 1), 1 + min(r, 1)), "minecraft:white_concrete_powder")
    p.set(6, 2, 12, YOTO, axis="y")
    p.lamp(6, 3, 12)
    p.entrance(6, 2, AIR)
    p.save()


def melon_patch():
    """Huerta de patillas con riego y una cerca viva de cardones. El compostador da trabajo a un granjero."""
    p = Piece("desierto/huerta", (11, 5, 11))
    p.fill((0, 10), (0, 0), (0, 10), SAND)
    p.fill((0, 10), (1, 4), (0, 10), AIR)
    # Salteados, porque dos cactus pegados se rompen, y a un bloque del borde, para que no los toque una duna
    for i in range(1, 10, 2):
        for x, z in ((1, i), (9, i), (i, 9), (i, 1)):
            if (x, z) != (5, 1):
                p.fill((x, x), (1, 1 + (x + z) // 2 % 3), (z, z), "minecraft:cactus", age=0)
    for z in range(3, 9):
        for x in (3, 7):
            p.set(x, 0, z, "minecraft:farmland", moisture=7)
            p.set(x, 1, z, "minecraft:melon_stem", age=7 if z % 2 else 4)
        for x in (4, 6):
            p.set(x, 0, z, DIRT)
        if z % 3 == 0:
            p.set(4 if z == 3 else 6, 1, z, "minecraft:melon")
        p.set(5, 0, z, "minecraft:water", level=0)  # Tierra solo en medio: una patilla junto a un cactus lo rompe
    for x in (4, 5, 6):
        p.set(x, 0, 2, DIRT)
    p.set(8, 1, 2, "minecraft:composter", level=0)
    p.fill((5, 5), (0, 0), (0, 1), SMOOTH)
    p.spawn(5, 0, 1, VILLAGERS, SMOOTH)
    p.entrance(5, 1, AIR)
    p.save()


def build():
    plaza()
    windmill()
    weavers()
    council()
    diner()
    look = {"wall": MUD, "roof": MAT}
    shop("desierto/tienda", **look)
    workshop("desierto/taller", **look)
    colors = list(COLORS)
    for i, job in enumerate(JOBS):
        family_ranch(job, colors[i % 4], (MUD, SLATS, P + "bahareque")[i % 3], i % 2 == 1).save()
    for color in colors:
        flat_house(color)
    goat_pen().save()
    salt_flat()
    melon_patch()
    streets("desierto", KERB, MUD, "calle_arena", lamp_post)

    for name in ("plaza", "molino", "tejedoras", "palabrero", "comedor", "taller", "tienda"):
        pool("desierto/" + name, [("desierto/" + name, 1)])
    pool("desierto/casas", [("desierto/rancho_" + job, 2) for job in JOBS] + [("desierto/cabo_" + c, 3) for c in colors]
         + [("desierto/corral", 5), ("desierto/salina", 3), ("desierto/huerta", 4)])
    dump(DATA / "tags/worldgen/biome/has_structure/pueblo_desierto.json", {"values": ["minecraft:desert"]})
