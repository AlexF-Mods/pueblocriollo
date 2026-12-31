#!/usr/bin/env python3
"""Genera las estructuras (.nbt) y los datos de worldgen del pueblo. Solo usa la biblioteca estándar.

Uso: python3 tools/build_town.py

Ejes de cada edificio: el frente mira al norte (z = 0) y "y = 0" es el piso. Una celda sin escribir deja el
terreno como estaba. Los bloques y entidades de mods que no estén instalados quedan como aire al generar.
"""
import gzip
import io
import json
import shutil
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "src/main/resources"
DATA = ROOT / "data/pueblocriollo"
MOD = "pueblocriollo:"
P = "puebloyparamo:"
DATA_VERSION = 5023  # Minecraft 26.3

SIDES = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
OPPOSITE = {"north": "south", "south": "north", "west": "east", "east": "west"}
COLORS = {"azul": "blue", "rojo": "red", "amarillo": "yellow", "verde": "green"}
# Zócalo, puerta y ventana que combinan con el balcón de cada color
BASES = {"azul": "zocalo_colonial", "rojo": "zocalo_rojo", "amarillo": "zocalo_amarillo", "verde": "zocalo_verde"}
DOORS = {"azul": "puerta_azul", "rojo": "puerta_roja", "amarillo": "puerta_tallada", "verde": "puerta_verde"}
WINDOWS = {"azul": "ventana_azul", "rojo": "ventana_roja", "amarillo": "ventana_madera", "verde": "ventana_verde"}
FLOWERS = {"azul": "maceta_novios", "rojo": "maceta_margaritas", "amarillo": "maceta_geranios", "verde": "maceta_geranios"}
# Cada uno sale en sus biomas, sin repetir ninguno, así que comparten lugares y frecuencia
TOWNS = ("pueblo", "pueblo_cafetero", "pueblo_costero", "pueblo_desierto", "pueblo_boyacense")
NEW_ROOF, OLD_ROOF, EARTH = P + "teja_barro", P + "teja_envejecida", P + "tapia_pisada"

VILLAGERS = "minecraft:village/plains/villagers"
WALL, BASE, STONE = P + "bahareque_encalado", P + "zocalo_colonial", P + "adoquin_colonial"
POST, FLOOR, LAMP = "minecraft:dark_oak_log", "minecraft:spruce_planks", P + "farol_colonial"
STEP = STONE + "_stairs"


# --- NBT -------------------------------------------------------------------------------------------------------------

class Double(float):
    pass


def _tag(value):
    if isinstance(value, bool):
        return 1
    if isinstance(value, int):
        return 3
    if isinstance(value, Double):
        return 6
    if isinstance(value, str):
        return 8
    if isinstance(value, list):
        return 9
    if isinstance(value, dict):
        return 10
    raise TypeError(type(value))


def _text(value):
    raw = value.encode()
    return struct.pack(">H", len(raw)) + raw


def _payload(value, out):
    tag = _tag(value)
    if tag == 1:
        out.write(struct.pack(">b", value))
    elif tag == 3:
        out.write(struct.pack(">i", value))
    elif tag == 6:
        out.write(struct.pack(">d", value))
    elif tag == 8:
        out.write(_text(value))
    elif tag == 9:
        out.write(struct.pack(">bi", _tag(value[0]) if value else 0, len(value)))
        for item in value:
            _payload(item, out)
    else:
        for key, item in value.items():
            out.write(struct.pack(">b", _tag(item)) + _text(key))
            _payload(item, out)
        out.write(b"\0")


def write_nbt(path, root):
    out = io.BytesIO()
    out.write(b"\x0a" + _text(""))
    _payload(root, out)
    path.parent.mkdir(parents=True, exist_ok=True)
    # mtime=0: el mismo script produce siempre los mismos bytes
    path.write_bytes(gzip.compress(out.getvalue(), 9, mtime=0))


def stairs_of(block):
    return block.removesuffix("_planks") + "_stairs"


# --- Plano de una pieza ----------------------------------------------------------------------------------------------

class Piece:
    def __init__(self, name, size, color="azul", wall=WALL, roof=NEW_ROOF):
        self.name, self.size, self.color, self.wall, self.roof = name, size, color, wall, roof
        self.cells, self.entities = {}, []

    def set(self, x, y, z, block, nbt=None, **props):
        w, h, d = self.size
        if not (0 <= x < w and 0 <= y < h and 0 <= z < d):
            raise ValueError(f"{self.name}: {(x, y, z)} fuera de {self.size}")
        self.cells[x, y, z] = (block, {k: str(v).lower() for k, v in props.items()}, nbt)

    def fill(self, xs, ys, zs, block, **props):
        for y in range(ys[0], ys[1] + 1):
            for z in range(zs[0], zs[1] + 1):
                for x in range(xs[0], xs[1] + 1):
                    self.set(x, y, z, block, **props)

    def walls(self, xs, ys, zs, block):
        for x in range(xs[0], xs[1] + 1):
            for z in range(zs[0], zs[1] + 1):
                if x in xs or z in zs:
                    self.fill((x, x), ys, (z, z), block)

    def jigsaw(self, x, y, z, facing, name, target, pool, final="minecraft:air"):
        flat = facing in SIDES
        self.set(x, y, z, "minecraft:jigsaw", {
            "id": "minecraft:jigsaw", "joint": "aligned" if flat else "rollable", "name": name,
            "target": target, "pool": pool, "final_state": final,
        }, orientation=facing + ("_up" if flat else "_north"))

    def entrance(self, x, y, final):
        self.jigsaw(x, y, 0, "north", MOD + "entrada", MOD + "entrada", "minecraft:empty", final)

    def spawn(self, x, y, z, pool, final):
        """Punto donde aparece un habitante, encima del bloque (x, y, z)."""
        self.jigsaw(x, y, z, "up", "minecraft:bottom", "minecraft:bottom", pool, final)

    def entity(self, x, y, z, entity, **nbt):
        self.entities.append({"blockPos": [x, y, z], "pos": [Double(x + 0.5), Double(y), Double(z + 0.5)],
                              "nbt": {"id": entity, **nbt}})

    def door(self, x, z, y=1, facing="south"):
        for y, half in ((y, "lower"), (y + 1, "upper")):
            self.set(x, y, z, P + DOORS[self.color], facing=facing, half=half, hinge="left", open=False, powered=False)

    def window(self, x, y, z, facing, open=True):
        """Ventana con reja hacia afuera; facing es el lado de la calle."""
        self.set(x, y, z, P + WINDOWS[self.color], facing=facing, open=open)

    def tall(self, x, y, z, block, facing):
        for dy, half in ((0, "lower"), (1, "upper")):
            self.set(x, y + dy, z, block, facing=facing, half=half)

    def rana(self, x, y, z):
        """Mesa de rana de juegoscriollos, de frente al norte. Necesita 3 bloques libres delante para tirar."""
        for dy, half in ((0, "lower"), (1, "upper")):
            self.set(x, y + dy, z, "juegoscriollos:juego_rana", {"id": "juegoscriollos:juego_rana"} if dy == 0 else None,
                     facing="north", half=half)

    def bed(self, x, y, foot_z, color):
        for z, part in ((foot_z, "foot"), (foot_z + 1, "head")):
            self.set(x, y, z, f"minecraft:{color}_bed", {"id": "minecraft:bed"}, facing="south", part=part, occupied=False)

    def chest(self, x, y, z, facing, loot):
        self.set(x, y, z, "minecraft:chest", {"id": "minecraft:chest", "LootTable": loot},
                 facing=facing, type="single", waterlogged=False)

    def lamp(self, x, y, z, hanging=False):
        self.set(x, y, z, LAMP, hanging=hanging, waterlogged=False)

    def gable_roof(self, eave_y, depth, wall_zs):
        """Techo a dos aguas de fachada a fondo, con los triángulos laterales cerrados y el interior abierto."""
        w = self.size[0]
        for z in range(depth):
            rise = min(z, depth - 1 - z)
            y = eave_y + rise
            if wall_zs[0] <= z <= wall_zs[1]:
                for x in range(w):
                    if x in (0, w - 1):
                        self.fill((x, x), (eave_y, y - 1), (z, z), self.wall)
                    elif z not in wall_zs:
                        self.fill((x, x), (eave_y, y - 1), (z, z), "minecraft:air")
            if depth % 2 and z == depth // 2:
                self.fill((0, w - 1), (y, y), (z, z), self.roof)
            else:
                self.fill((0, w - 1), (y, y), (z, z), stairs_of(self.roof),
                          facing="south" if z < depth / 2 else "north", half="bottom", shape="straight", waterlogged=False)

    def _connect(self):
        """Al generar no se recalculan las uniones: balcones y vidrios deben quedar conectados aquí."""
        def joins(block):
            return block.endswith(("glass_pane", "_fence", P + "cerca_guadua")) or block.startswith(P + "balcon_")
        solid = {WALL, EARTH, STONE, POST, FLOOR, P + "bahareque", P + "guadua", NEW_ROOF, OLD_ROOF, *(P + base for base in BASES.values()),
                 "minecraft:packed_mud", "minecraft:stripped_spruce_log", "minecraft:spruce_planks"}
        for (x, y, z), (block, props, _) in self.cells.items():
            if joins(block):
                for side, (dx, dz) in SIDES.items():
                    near = self.cells.get((x + dx, y, z + dz), ("", {}, None))[0]
                    props[side] = str(joins(near) or near in solid).lower()
                props["waterlogged"] = "false"

    def save(self):
        self._connect()
        palette, index, blocks = [], {}, []
        for (x, y, z), (block, props, nbt) in sorted(self.cells.items(), key=lambda c: (c[0][1], c[0][2], c[0][0])):
            key = (block, tuple(sorted(props.items())))
            if key not in index:
                index[key] = len(palette)
                palette.append({"id": block, "properties": props} if props else {"id": block})
            blocks.append({"pos": [x, y, z], "state": index[key], **({"nbt": nbt} if nbt else {})})
        write_nbt(DATA / f"structure/{self.name}.nbt", {
            "DataVersion": DATA_VERSION, "size": list(self.size), "palette": palette, "blocks": blocks,
            "entities": self.entities})


# --- Edificios -------------------------------------------------------------------------------------------------------

def shell(name, w, depth, wall_h=3, color="azul", extra=0, wall=WALL, roof=NEW_ROOF):
    """Casa cerrada: paredes en z = 1..depth-2, techo con alero sobre z = 0 y z = depth-1, puerta al centro."""
    p = Piece(name, (w, wall_h + 1 + (depth + 1) // 2 + extra, depth), color, wall, roof)
    back, mid = depth - 2, w // 2
    p.fill((0, w - 1), (0, 0), (1, back), FLOOR)
    p.walls((0, w - 1), (0, 1), (1, back), P + BASES[color] if wall == WALL else wall)
    p.walls((0, w - 1), (2, wall_h), (1, back), wall)
    p.fill((1, w - 2), (1, wall_h), (2, back - 1), "minecraft:air")
    for x in (0, w - 1):
        for z in (1, back):
            p.fill((x, x), (1, wall_h), (z, z), POST, axis="y")
    p.gable_roof(wall_h, depth, (1, back))
    p.fill((0, w - 1), (1, wall_h - 1), (0, 0), "minecraft:air")
    p.fill((mid, mid), (0, 0), (1, 1), FLOOR)
    p.door(mid, 1)
    p.entrance(mid, 0, STEP + "[facing=south,half=bottom,shape=straight,waterlogged=false]")
    for x in (mid - 2, mid + 2):
        p.window(x, 2, 1, "north")
        p.set(x, 1, 0, P + FLOWERS[color], facing="north")
    return p


def planter(p, x, z, y=0):
    p.set(x, y, z, P + BASES[p.color])
    p.set(x, y + 1, z, "minecraft:flowering_azalea_leaves", persistent=True, distance=7, waterlogged=False)


def beam_with_lamp(p, y, z):
    p.fill((1, p.size[0] - 2), (y, y), (z, z), POST, axis="x")
    p.lamp(p.size[0] // 2, y - 1, z, hanging=True)


def house(name, color, job=None, wall=WALL, roof=NEW_ROOF):
    """Casa de una familia, con el puesto de trabajo de un oficio si se pide."""
    p = shell(name, 7, 9, color=color, wall=wall, roof=roof)
    for x, side in ((0, "west"), (6, "east")):
        planter(p, x, 0)
        p.window(x, 2, 4, side)
    p.window(3, 2, 7, "south")
    beam_with_lamp(p, 4, 4)
    p.bed(1, 1, 5, COLORS[color])
    p.spawn(3, 0, 4, VILLAGERS, FLOOR)
    p.set(1, 1, 2, "homestead:table")
    p.set(1, 1, 3, "homestead:chair", facing="north")
    p.set(1, 2, 2, "homestead:lampara", facing="south", lit=True)
    if job:
        block, props = job
        p.set(5, 1, 6, block, **props)
        p.bed(2, 1, 5, COLORS[color])  # cama libre: los aldeanos solo crían si sobra alguna
        p.chest(5, 1, 5, "west", "minecraft:chests/village/village_plains_house")
    else:
        p.bed(5, 1, 5, COLORS[color])
        p.spawn(3, 0, 5, VILLAGERS, FLOOR)
        p.set(5, 1, 2, "homestead:drawer", facing="west")
        p.set(5, 2, 2, "homestead:televisor", facing="west", lit=False)
    p.save()


def balcony_house(name, color, balcony=None, roof=NEW_ROOF, wall=WALL):
    """Casa de dos pisos con balcón corrido sobre la calle, del color de la casa o de otro. Las camas quedan abajo, donde llegan los aldeanos."""
    balcony = P + "balcon_" + (balcony or color)
    p = shell(name, 9, 10, wall_h=7, color=color, roof=roof, wall=wall)
    p.fill((0, 8), (4, 4), (0, 0), FLOOR)
    p.fill((1, 7), (4, 4), (2, 7), FLOOR)
    p.walls((0, 8), (4, 4), (1, 8), POST)
    p.fill((0, 8), (5, 5), (0, 0), balcony)
    for x in (0, 8):
        p.fill((x, x), (6, 6), (0, 0), balcony)
        p.fill((x, x), (0, 0), (0, 0), P + BASES[color])
        p.fill((x, x), (1, 3), (0, 0), POST, axis="y")
        for z in (3, 6):
            for y in (2, 6):
                p.window(x, y, z, "west" if x == 0 else "east", open=z == 3)
    p.door(4, 1, y=5)
    p.window(2, 6, 1, "north")
    p.window(6, 6, 1, "north")
    p.fill((1, 1), (1, 4), (7, 7), "minecraft:ladder", facing="north", waterlogged=False)
    p.bed(3, 1, 6, COLORS[color])
    p.bed(6, 1, 6, COLORS[color])
    for x in (3, 5):
        p.spawn(x, 0, 4, VILLAGERS, FLOOR)
    p.lamp(4, 3, 4, hanging=True)
    p.set(7, 1, 2, "homestead:table")
    p.set(7, 1, 3, "homestead:chair", facing="north")
    p.set(7, 2, 2, "homestead:lampara", facing="south", lit=True)
    p.tall(7, 1, 5, "homestead:nevera", "west")
    p.tall(7, 5, 5, "homestead:armario", "west")
    p.set(2, 5, 3, "homestead:mecedora", facing="north")
    beam_with_lamp(p, 8, 4)
    p.chest(7, 5, 7, "west", "minecraft:chests/village/village_plains_house")
    p.set(4, 5, 7, "homestead:hamaca", facing="east", part="foot")
    p.set(5, 5, 7, "homestead:hamaca", facing="east", part="head")
    p.save()


def shop(name="plaza/tienda", **look):
    """Tienda de barrio: el tendero atiende tras el mostrador; los barriles dan trabajo a un pescador."""
    p = shell(name, 9, 9, color="rojo", **look)
    for i, x in enumerate(range(9)):
        p.set(x, 3, 0, "minecraft:red_wool" if i % 2 == 0 else "minecraft:yellow_wool")
    for x in range(2, 8):
        p.set(x, 1, 4, "minecraft:dark_oak_slab", type="top", waterlogged=False)
    for x in (2, 3, 5, 6):
        p.set(x, 1, 6, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="north", open=False)
        p.set(x, 2, 6, "minecraft:bookshelf")
    p.bed(7, 1, 5, COLORS["rojo"])  # Las casas quedan lejos: quien nace en la plaza necesita cama aquí mismo
    p.set(7, 1, 2, "homestead:silla_rimax_roja", facing="west")
    p.set(1, 1, 2, "homestead:silla_rimax_azul", facing="east")
    beam_with_lamp(p, 4, 4)
    p.spawn(4, 0, 2, VILLAGERS, FLOOR)
    p.entity(4, 1, 5, "comerciocriollo:tendero")
    p.set(3, 2, 0, P + "letrero_tienda", facing="north")
    for x in (0, 8):
        planter(p, x, 0)
        p.window(x, 2, 5, "west" if x == 0 else "east")
    p.save()


def workshop(name="plaza/taller", **look):
    """Taller con cortina metálica, abierta de fábrica: el mecánico vende vehículos; la mesa de herrería y el alto horno dan trabajo."""
    p = shell(name, 9, 10, color="azul", **look)
    for y in (1, 2, 3):
        p.fill((3, 5), (y, y), (1, 1), P + "cortina_metalica_azul", facing="north", open=True, powered=False, top=y == 3)
    p.fill((2, 6), (0, 0), (1, 8), STONE)
    for x in (3, 5):
        p.set(x, 0, 0, STEP, facing="south", half="bottom", shape="straight", waterlogged=False)
    p.set(1, 1, 7, "minecraft:smithing_table")
    p.set(2, 1, 7, "minecraft:anvil", facing="north")
    p.set(6, 1, 7, "minecraft:blast_furnace", {"id": "minecraft:blast_furnace"}, facing="north", lit=False)
    # Llantas y repuestos
    p.fill((7, 7), (1, 2), (6, 7), "minecraft:black_wool")
    p.bed(1, 1, 4, COLORS["azul"])
    p.bed(7, 1, 3, COLORS["azul"])
    p.set(1, 1, 3, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="east", open=False)
    beam_with_lamp(p, 4, 4)
    p.spawn(6, 0, 4, VILLAGERS, STONE)
    p.entity(4, 1, 5, "comerciocriollo:mecanico")
    p.set(1, 2, 0, P + "letrero_taller", facing="north")
    for x in (0, 8):
        planter(p, x, 0)
        p.window(x, 2, 5, "west" if x == 0 else "east")
    p.save()


def church():
    """Iglesia con espadaña; el soporte para pociones da trabajo al clérigo."""
    p = shell("plaza/iglesia", 9, 14, wall_h=5, color="amarillo", extra=1)
    top = p.size[1] - 1
    for y in range(6, top + 1):
        half = 4 if y < 9 else 2 if y < 12 else 1
        p.fill((4 - half, 4 + half), (y, y), (1, 1), WALL)
    p.fill((4, 4), (9, 10), (1, 1), "minecraft:air")
    p.set(4, 10, 1, "minecraft:bell", {"id": "minecraft:bell"}, attachment="ceiling", facing="north", powered=False)
    p.fill((4, 4), (4, 5), (1, 1), "minecraft:yellow_stained_glass")
    for z in (4, 6, 8):
        for x in (0, 8):
            p.fill((x, x), (3, 4), (z, z), "minecraft:yellow_stained_glass")
        for x in (2, 3, 5, 6):
            p.set(x, 1, z, "minecraft:dark_oak_stairs", facing="north", half="bottom", shape="straight", waterlogged=False)
    p.fill((1, 7), (0, 0), (10, 11), STONE)
    p.set(4, 1, 11, "minecraft:brewing_stand", {"id": "minecraft:brewing_stand"},
          has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)
    for x in (2, 6):
        p.set(x, 1, 11, BASE)
        p.lamp(x, 2, 11)
    p.bed(1, 1, 10, COLORS["amarillo"])
    p.lamp(4, 5, 6, hanging=True)
    p.fill((1, 7), (6, 6), (6, 6), POST, axis="x")
    p.spawn(4, 0, 9, VILLAGERS, FLOOR)
    p.save()


def cafe():
    """Fonda abierta con olla de barro sobre fogata, mesas y sillas Rimax."""
    p = Piece("plaza/fonda", (9, 9, 9))
    p.fill((0, 8), (0, 0), (0, 8), STONE)
    p.fill((0, 8), (1, 3), (0, 8), "minecraft:air")
    for x in (0, 8):
        for z in (0, 7):
            p.fill((x, x), (1, 3), (z, z), POST, axis="y")
    p.fill((1, 7), (1, 1), (7, 7), BASE)
    p.fill((1, 7), (2, 3), (7, 7), WALL)
    p.gable_roof(4, 9, (0, 8))
    for x in (0, 8):
        for z in range(1, 8):
            p.fill((x, x), (4, 3 + min(z, 8 - z)), (z, z), WALL)
    p.set(4, 1, 6, "minecraft:campfire", {"id": "minecraft:campfire"}, facing="north", lit=True, signal_fire=False, waterlogged=False)
    p.set(4, 2, 6, "gastronomia:olla_barro", {"id": "gastronomia:olla_barro"}, facing="north", lit=False)
    p.set(6, 1, 6, "minecraft:smoker", {"id": "minecraft:smoker"}, facing="north", lit=False)
    p.set(2, 1, 6, "minecraft:barrel", {"id": "minecraft:barrel"}, facing="north", open=False)
    for x, color in ((2, "blanca"), (6, "azul")):
        p.set(x, 1, 3, "homestead:table")
        p.set(x - 1, 1, 3, "homestead:silla_rimax_" + color, facing="east")
        p.set(x + 1, 1, 3, "homestead:silla_rimax_" + color, facing="west")
    p.fill((1, 7), (4, 4), (4, 4), POST, axis="x")
    p.lamp(2, 3, 4, hanging=True)
    p.lamp(6, 3, 4, hanging=True)
    p.set(1, 3, 0, P + "letrero_fonda", facing="east")
    p.spawn(4, 0, 3, VILLAGERS, STONE)
    p.entrance(4, 0, STEP + "[facing=south,half=bottom,shape=straight,waterlogged=false]")
    p.save()


def farm():
    """Finca cafetera: el compostador da trabajo a un granjero, que cuida el trigo."""
    p = Piece("casas/finca", (11, 5, 11))
    p.fill((0, 10), (0, 0), (0, 10), "minecraft:grass_block", snowy=False)
    p.fill((0, 10), (1, 4), (0, 10), "minecraft:air")
    p.walls((0, 10), (1, 1), (0, 10), P + "balcon_amarillo")
    for z in range(2, 9):
        for x in (2, 3, 4, 6, 7, 8):
            p.set(x, 0, z, "minecraft:farmland", moisture=7)
            if x < 5:
                p.set(x, 1, z, "minecraft:wheat", age=(x + z) % 8)
            else:
                p.set(x, 1, z, "gastronomia:coffee_crop", age=(x + z) % 4)
        p.set(5, 0, z, "minecraft:water" if z % 3 == 2 else "minecraft:dirt_path", **({"level": 0} if z % 3 == 2 else {}))
    p.set(9, 1, 1, "minecraft:composter", level=0)
    for x in (0, 10):
        for z in (0, 10):
            p.set(x, 1, z, POST, axis="y")
            p.lamp(x, 2, z)
    p.spawn(5, 0, 1, VILLAGERS, "minecraft:grass_block")
    p.entrance(5, 1, "minecraft:dark_oak_fence_gate[facing=south,in_wall=false,open=false,powered=false]")
    p.save()


def stall(p, x0, z0, facing, colors, sign, goods, backs, seller):
    """Puesto de mercado de 4 x 3 con toldo a rayas. Los lados quedan abiertos para que quien vende pueda salir.

    facing es el lado del mostrador; goods, lo que va sobre las dos casillas del mostrador; backs, lo que va detrás.
    """
    def at(along, back):  # along: 0 a 3 a lo ancho; back: 0 en el mostrador, 2 en el fondo
        return (x0 + along, z0 + 2 - back) if facing == "south" else (x0 + back, z0 + along)

    for along in range(4):
        for back in range(3):
            x, z = at(along, back)
            p.set(x, 4, z, "minecraft:" + colors[along % 2] + "_wool")
    for along in (0, 3):
        for back in (0, 2):
            x, z = at(along, back)
            p.fill((x, x), (1, 3), (z, z), "minecraft:dark_oak_fence")
    for along in (1, 2):
        x, z = at(along, 0)
        p.set(x, 1, z, "minecraft:stripped_oak_log", axis="y")
        p.set(x, 2, z, goods[along - 1][0], **goods[along - 1][1])
        x, z = at(along, 2)
        p.set(x, 1, z, backs[along - 1][0], **backs[along - 1][1])
    x, z = at(1, 0)
    p.set(x, 3, z, P + sign, facing=facing)
    x, z = at(1, 1)
    p.entity(x, 1, z, seller)


def plaza():
    n, c = 25, 12
    p = Piece("plaza/plaza", (n, 9, n))
    p.fill((0, n - 1), (1, 8), (0, n - 1), "minecraft:air")
    p.fill((0, n - 1), (0, 0), (0, n - 1), STONE)
    for r in (4, 8):
        p.walls((c - r, c + r), (0, 0), (c - r, c + r), "minecraft:bricks")
    # Fuente central
    p.walls((c - 2, c + 2), (1, 1), (c - 2, c + 2), BASE)
    p.fill((c - 1, c + 1), (1, 1), (c - 1, c + 1), "minecraft:water", level=0)
    p.fill((c, c), (1, 3), (c, c), BASE)
    p.lamp(c, 4, c)
    # Campana: punto de reunión de los aldeanos
    p.set(c, 1, 5, BASE)
    p.set(c, 2, 5, "minecraft:bell", {"id": "minecraft:bell"}, attachment="floor", facing="north", powered=False)
    # Tablero de encargos, a la altura de los ojos y mirando a la plaza
    p.set(9, 1, 3, BASE)
    p.set(9, 2, 3, "comerciocriollo:tablero_encargos", {"id": "comerciocriollo:tablero_encargos"}, facing="south")
    # Jardineras con árbol en las cuatro esquinas interiores
    for x in (5, n - 6):
        for z in (5, n - 6):
            p.walls((x - 1, x + 1), (1, 1), (z - 1, z + 1), BASE)
            p.set(x, 1, z, "minecraft:dirt")
            leaves = {"persistent": True, "distance": 7, "waterlogged": False}
            p.fill((x - 2, x + 2), (5, 6), (z - 2, z + 2), "minecraft:flowering_azalea_leaves", **leaves)
            p.fill((x - 1, x + 1), (7, 7), (z - 1, z + 1), "minecraft:azalea_leaves", **leaves)
            p.fill((x, x), (2, 6), (z, z), "minecraft:oak_log", axis="y")
    # Tarima del picó, con sillas para oírlo
    p.fill((c - 2, c + 2), (1, 1), (19, 21), P + "adoquin_colonial_slab", type="bottom", waterlogged=False)
    p.set(c, 1, 20, STONE)
    p.set(c, 2, 20, "musicacriolla:pico", {"id": "musicacriolla:pico"}, facing="north", playing=False)
    for x, color in ((c - 3, "roja"), (c - 1, "blanca"), (c + 1, "azul"), (c + 3, "roja")):
        p.set(x, 1, 16, "homestead:silla_rimax_" + color, facing="south")
    for x in (1, n - 2):
        for z in (1, 9, 15, n - 2):
            p.fill((x, x), (1, 2), (z, z), BASE)
            p.lamp(x, 3, z)
    # Habitantes
    for x, z in ((8, 8),):
        p.spawn(x, 0, z, VILLAGERS, STONE)
    p.spawn(16, 0, 16, "minecraft:village/common/iron_golem", STONE)
    p.spawn(9, 0, 5, "minecraft:village/common/cats", STONE)
    p.entity(20, 1, 12, "comerciocriollo:vendedor_ambulante")
    # Puestos de mercado: panadería junto al tablero y artesanías al oriente
    stall(p, 14, 2, "south", ("red", "white"), "letrero_panaderia",
          (("minecraft:cake", {"bites": 0}), (P + "maceta_geranios", {})),
          (("minecraft:hay_block", {"axis": "y"}), ("minecraft:pumpkin", {})), "comerciocriollo:panadera")
    stall(p, 20, 14, "west", ("magenta", "yellow"), "letrero_sombreros",
          ((P + "maceta_novios", {}), ("minecraft:orange_carpet", {})),
          (("minecraft:magenta_wool", {}), ("minecraft:cyan_wool", {})), "comerciocriollo:artesana")
    # Cuatro calles y dos lotes por lado
    lots = {("north", 5): "iglesia", ("south", 5): "tienda", ("east", 5): "fonda", ("west", 5): "taller"}
    for side in SIDES:
        for at in (5, c, 19):
            x, z = {"north": (at, 0), "south": (at, n - 1), "west": (0, at), "east": (n - 1, at)}[side]
            if at == c:
                p.jigsaw(x, 1, z, side, MOD + "calle", MOD + "calle", MOD + "salidas")
            else:
                p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", MOD + lots.get((side, at), "casas_plaza"))
    p.save()


# --- Calles: siguen el terreno columna a columna ---------------------------------------------------------------------

def street(name, length, lots=(), end=True, lamp_z=None):
    p = Piece("calles/" + name, (5, 5, length))
    p.fill((1, 3), (0, 0), (0, length - 1), STONE)
    p.fill((1, 3), (1, 3), (0, length - 1), "minecraft:air")
    # Una pieza puede unirse por cualquiera de sus dos puntas, así que ambas deben poder seguir la calle
    p.jigsaw(2, 1, 0, "north", MOD + "calle", MOD + "calle", MOD + "calles" if end else "minecraft:empty")
    if end:
        p.jigsaw(2, 1, length - 1, "south", MOD + "calle", MOD + "calle", MOD + "calles")
    for z in lots:
        for x, side in ((0, "west"), (4, "east")):
            p.fill((x, x), (0, 0), (z, z), STONE)
            p.jigsaw(x, 1, z, side, MOD + "entrada", MOD + "entrada", MOD + "casas")
    if lamp_z is not None:
        x = 2 if not end else 0
        p.fill((x, x), (1, 2), (lamp_z, lamp_z), BASE)
        p.lamp(x, 3, lamp_z)
    p.save()


def crossroad():
    p = Piece("calles/cruce", (5, 4, 5))
    p.fill((0, 4), (0, 0), (0, 4), STONE)
    p.fill((0, 4), (1, 3), (0, 4), "minecraft:air")
    for x, z, side in ((2, 0, "north"), (2, 4, "south"), (0, 2, "west"), (4, 2, "east")):
        p.jigsaw(x, 1, z, side, MOD + "calle", MOD + "calle", MOD + "calles")
    p.save()


# --- Datos de worldgen -----------------------------------------------------------------------------------------------

def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def pool(name, entries, fallback="minecraft:empty", street_piece=None):
    """street_piece: lista de procesadores de las piezas que siguen el terreno; sin ella, la pieza es rígida."""
    dump(DATA / f"worldgen/template_pool/{name}.json", {
        "elements": [{"weight": weight, "element": {
            "element_type": "minecraft:single_pool_element",
            "location": MOD + piece,
            "processors": street_piece if street_piece else {"processors": []},
            "projection": "terrain_matching" if street_piece else "rigid",
        }} for piece, weight in entries],
        "fallback": fallback})


# Un puesto de trabajo por cada oficio de aldeano que no tenga ya edificio propio
JOBS = {
    "bibliotecario": ("minecraft:lectern", {"facing": "west", "has_book": False, "powered": False}),
    "cartografo": ("minecraft:cartography_table", {}),
    "flechero": ("minecraft:fletching_table", {}),
    "herrero_armaduras": ("minecraft:blast_furnace", {"facing": "west", "lit": False}),
    "herrero_armas": ("minecraft:grindstone", {"face": "floor", "facing": "west"}),
    "herrero_herramientas": ("minecraft:smithing_table", {}),
    "pastor": ("minecraft:loom", {"facing": "west"}),
    "albanil": ("minecraft:stonecutter", {"facing": "west"}),
    "talabartero": ("minecraft:cauldron", {}),
    "granjero": ("minecraft:composter", {"level": 0}),
    "clerigo": ("minecraft:brewing_stand", {"has_bottle_0": False, "has_bottle_1": False, "has_bottle_2": False}),
}


def main():
    for folder in ("structure", "worldgen", "tags"):
        shutil.rmtree(DATA / folder, ignore_errors=True)

    plaza()
    shop()
    workshop()
    church()
    cafe()
    farm()
    colors = list(COLORS)
    for i, color in enumerate(colors):
        house("casas/casa_" + color, color)
        balcony_house("casas/balcon_" + color, color, roof=(NEW_ROOF, OLD_ROOF)[i % 2])
    for i, (job, block) in enumerate(JOBS.items()):
        # Una de cada tres es de tapia, con la teja vieja
        rustic = i % 3 == 2
        house("casas/" + job, colors[i % 4], block, *((EARTH, OLD_ROOF) if rustic else ()))
    street("salida", 16, lamp_z=8)
    street("recta", 17, lots=(8,), lamp_z=1)
    street("final", 3, end=False, lamp_z=2)
    crossroad()

    pool("plaza", [("plaza/plaza", 1)])
    for name in ("iglesia", "tienda", "fonda", "taller"):
        pool(name, [("plaza/" + name, 1)])
    homes = [(f"casas/casa_{c}", 2) for c in colors] + [(f"casas/balcon_{c}", 2) for c in colors] + [("casas/" + job, 2) for job in JOBS]
    pool("casas", homes + [("casas/finca", 3)])
    pool("casas_plaza", homes)  # La finca es tan ancha que junto a la plaza le quitaría el sitio a la calle
    pool("salidas", [("calles/salida", 1)], street_piece=MOD + "calle")
    pool("calles", [("calles/recta", 4), ("calles/cruce", 2)], MOD + "finales", street_piece=MOD + "calle")
    pool("finales", [("calles/final", 1)], street_piece=MOD + "calle")

    def rule(block, location, output, chance=None):
        test = {"predicate_type": "minecraft:block_match", "block": block}
        if chance:
            test = {"predicate_type": "minecraft:random_block_match", "block": block, "probability": chance}
        where = {"predicate_type": "minecraft:block_match", "block": location} if location else {"predicate_type": "minecraft:always_true"}
        return {"input_predicate": test, "location_predicate": where, "output_state": output}
    def surface(name, *rules):
        dump(DATA / f"worldgen/processor_list/{name}.json", {"processors": [{"processor_type": "minecraft:rule", "rules": list(rules)}]})
    bridge, moss = rule(STONE, "minecraft:water", "minecraft:dark_oak_planks"), rule(STONE, None, "minecraft:mossy_cobblestone", 0.08)
    surface("calle", bridge, moss)
    surface("calle_ancha", bridge, rule("minecraft:bricks", "minecraft:water", "minecraft:dark_oak_planks"), moss)

    surface("calle_arena", rule("minecraft:packed_mud", "minecraft:water", "minecraft:dark_oak_planks"),
            rule("minecraft:cut_sandstone", "minecraft:water", "minecraft:dark_oak_planks"))

    surface("calle_piedra", rule("minecraft:cobblestone", "minecraft:water", "minecraft:dark_oak_planks"),
            rule("minecraft:polished_andesite", "minecraft:water", "minecraft:dark_oak_planks"),
            rule("minecraft:cobblestone", None, "minecraft:mossy_cobblestone", 0.12))

    def town(name, plaza_pool, kind="minecraft:jigsaw", **extra):
        dump(DATA / f"worldgen/structure/{name}.json", {
            "type": kind, "biomes": f"#{MOD}has_structure/{name}", "step": "surface_structures",
            "terrain_adaptation": "beard_thin", "spawn_overrides": {}, "start_pool": MOD + plaza_pool, "size": 5,
            "start_height": {"absolute": 0}, "project_start_to_heightmap": "WORLD_SURFACE_WG",
            "max_distance_from_center": 100, "use_expansion_hack": False} | extra)
    town("pueblo", "plaza")
    # Los bosques son más quebrados que las llanuras: este pueblo descarta las laderas (ver TownStructure)
    town("pueblo_cafetero", "cafetero/plaza", MOD + "pueblo", max_step=7, max_rise=16,
         max_street_step=2)
    # El puerto busca la orilla más cercana y se gira hacia el mar (ver PortStructure). Más de 78 no cabría en su búsqueda
    town("pueblo_costero", "costero/plaza", MOD + "puerto", max_step=6, max_distance_from_center=78)
    # Hay pocos desiertos y poca tierra fría pareja: con límites más holgados sale cerca del doble y las rampas alcanzan
    town("pueblo_desierto", "desierto/plaza", MOD + "pueblo", max_step=9, max_rise=20, max_street_step=3)
    town("pueblo_boyacense", "boyacense/plaza", MOD + "pueblo", max_step=9, max_rise=20, max_street_step=3)
    dump(DATA / "worldgen/structure_set/pueblos.json", {
        "placement": {"type": "minecraft:random_spread", "salt": 1810202607, "spacing": 32, "separation": 12,
                      "exclusion_zone": {"other_set": "minecraft:villages", "chunk_count": 10}},
        "structures": [{"structure": MOD + name, "weight": 1} for name in TOWNS]})
    dump(DATA / "tags/worldgen/biome/has_structure/pueblo.json", {"values": [
        "minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna", "minecraft:meadow"]})
    dump(ROOT / "data/minecraft/tags/worldgen/structure/village.json", {"values": [MOD + name for name in TOWNS]})
    dump(DATA / "tags/worldgen/structure/pueblos.json", {"values": [MOD + name for name in TOWNS]})
    # Lo que TownStructure reconoce como calle al convertir los escalones en rampas
    dump(DATA / "tags/block/calles.json", {"values": [
        "puebloyparamo:adoquin_colonial", "minecraft:mossy_cobblestone", "minecraft:bricks", "minecraft:dark_oak_planks",
        "minecraft:packed_mud", "minecraft:cut_sandstone", "minecraft:cobblestone", "minecraft:polished_andesite"]})
    dump(ROOT / "data/pueblocriollo/tags/worldgen/structure/no_lakes.json",
         {"values": [MOD + name for name in (*TOWNS, "finca_cafetera", "trapiche", "capilla", "parador", "caserio", "rancheria", "finca_papera")]})
    import coffee_town  # Usan Piece y las listas de este archivo, así que se cargan al final
    import desert_town
    import highland_town
    import port_town
    import road_buildings
    coffee_town.build()
    port_town.build()
    desert_town.build()
    highland_town.build()
    road_buildings.build()
    icon(ROOT / "assets/pueblocriollo/icon.png")


def icon(path):
    """Casita de teja y zócalo azul, 16x16 ampliada a 128x128."""
    art = ["................", "................", ".......oo.......", ".....oorroo.....", "...oorrrrrroo...",
           ".oorrRrrRrrRroo.", "orrRrrRrrRrrRrro", "oooooooooooooooo", ".owwwwwwwwwwwwo.", ".owbbwwddwwbbwo.",
           ".owbbwdDDdwbbwo.", ".owwwwdDDdwwwwo.", ".ozzzzdDDdzzzzo.", ".ozzzzdDDdzzzzo.", ".oooooooooooooo.", "................"]
    rgba = {".": (0, 0, 0, 0), "o": (58, 32, 24, 255), "r": (196, 92, 52, 255), "R": (156, 66, 38, 255),
            "w": (240, 232, 214, 255), "b": (52, 104, 176, 255), "d": (92, 56, 34, 255), "D": (124, 78, 46, 255),
            "z": (44, 88, 150, 255)}
    rows = b"".join((b"\0" + b"".join(bytes(rgba[c]) * 8 for c in row)) * 8 for row in art)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 128, 128, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    main()
