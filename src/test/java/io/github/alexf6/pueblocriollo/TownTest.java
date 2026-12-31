package io.github.alexf6.pueblocriollo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import org.junit.jupiter.api.Test;

/** Comprueba que las piezas del pueblo encajan y que un aldeano puede vivir y trabajar en él. */
class TownTest {

    private static final String ID = "pueblocriollo";
    private static final Path DATA = Path.of("src/main/resources/data/" + ID);
    private static final Path POOLS = DATA.resolve("worldgen/template_pool");
    private static final Path STRUCTURES = DATA.resolve("structure");

    /** Un bloque por cada uno de los 13 oficios de aldeano. */
    private static final Set<String> JOB_SITES = Set.of(
            "blast_furnace", "smoker", "cartography_table", "brewing_stand", "composter", "barrel", "fletching_table",
            "cauldron", "lectern", "stonecutter", "loom", "smithing_table", "grindstone");

    private record Cell(String block, CompoundTag nbt, CompoundTag properties) {
    }

    @Test
    void everyPoolPointsToAnExistingPieceAndPool() throws IOException {
        Pattern location = Pattern.compile("\"location\": \"" + ID + ":([a-z_/]+)\"");
        Pattern fallback = Pattern.compile("\"fallback\": \"" + ID + ":([a-z_/]+)\"");
        Set<String> used = new HashSet<>();
        for (Path file : files(POOLS, ".json")) {
            String json = Files.readString(file);
            for (Matcher m = location.matcher(json); m.find(); ) {
                assertTrue(Files.exists(STRUCTURES.resolve(m.group(1) + ".nbt")), file + " -> " + m.group(1));
                used.add(m.group(1));
            }
            for (Matcher m = fallback.matcher(json); m.find(); ) {
                assertTrue(Files.exists(POOLS.resolve(m.group(1) + ".json")), file + " -> " + m.group(1));
            }
        }
        assertEquals(files(STRUCTURES, ".nbt").size(), used.size(), "hay piezas que ninguna lista usa");
    }

    @Test
    void everyConnectorAsksForAnExistingPool() throws IOException {
        for (Path file : files(STRUCTURES, ".nbt")) {
            for (Cell cell : read(file).values()) {
                if (cell.block().equals("minecraft:jigsaw")) {
                    String pool = cell.nbt().getStringOr("pool", "");
                    assertTrue(pool.startsWith("minecraft:")
                            || Files.exists(POOLS.resolve(pool.substring(ID.length() + 1) + ".json")), file + " -> " + pool);
                }
            }
        }
    }

    @Test
    void everyVillagerProfessionHasAWorkplace() throws IOException {
        Set<String> found = new HashSet<>();
        for (Path file : files(STRUCTURES, ".nbt")) {
            read(file).values().forEach(cell -> found.add(cell.block().replace("minecraft:", "")));
        }
        found.retainAll(JOB_SITES);
        assertEquals(JOB_SITES, found);
    }

    @Test
    void everyHouseHasBedsForItsVillagersAndTheTownHasABell() throws IOException {
        List<Path> homes = new ArrayList<>(files(STRUCTURES.resolve("casas"), ".nbt"));
        homes.add(STRUCTURES.resolve("camino/finca_cafetera.nbt"));
        homes.add(STRUCTURES.resolve("camino/caserio.nbt"));
        homes.add(STRUCTURES.resolve("camino/rancheria.nbt"));
        homes.add(STRUCTURES.resolve("camino/finca_papera.nbt"));
        files(STRUCTURES.resolve("cafetero"), ".nbt").stream()
                .filter(file -> file.getFileName().toString().matches("(corredor|balcon)_.*|iglesia.*|cafe\\.nbt|cooperativa.*"))
                .forEach(homes::add);
        files(STRUCTURES.resolve("costero"), ".nbt").stream()
                .filter(file -> file.getFileName().toString().matches("(isla|balcon)_.*|restaurante.*"))
                .forEach(homes::add);
        files(STRUCTURES.resolve("desierto"), ".nbt").stream()
                .filter(file -> file.getFileName().toString().matches("(rancho|cabo)_.*|(tejedoras|palabrero|comedor|tienda|taller)\\.nbt"))
                .forEach(homes::add);
        files(STRUCTURES.resolve("boyacense"), ".nbt").stream()
                .filter(file -> file.getFileName().toString().matches("(casa|casona)_.*|(iglesia|panaderia|alfareria|ruanas|molino|tienda|taller)\\.nbt"))
                .forEach(homes::add);
        for (Path file : homes) {
            if (file.endsWith("finca.nbt")) {
                continue;
            }
            long beds = 0;
            long villagers = 0;
            for (Cell cell : read(file).values()) {
                if (cell.block().endsWith("_bed") && cell.properties().getStringOr("part", "").equals("head")) {
                    beds++;
                }
                if (cell.block().equals("minecraft:jigsaw") && cell.nbt().getStringOr("pool", "").endsWith("/villagers")) {
                    villagers++;
                }
            }
            assertTrue(villagers > 0 && beds >= villagers, file + ": " + beds + " camas, " + villagers + " aldeanos");
        }
        for (String plaza : List.of("plaza/plaza", "cafetero/plaza", "costero/plaza", "desierto/plaza", "boyacense/plaza")) {
            assertTrue(read(STRUCTURES.resolve(plaza + ".nbt")).values().stream()
                    .anyMatch(cell -> cell.block().equals("minecraft:bell")), plaza);
        }
    }

    /** Los pueblos comparten lugares: con un bioma repetido saldría uno u otro al azar. */
    @Test
    void townsDoNotShareBiomes() throws IOException {
        Path tags = DATA.resolve("tags/worldgen/biome/has_structure");
        Set<String> biomes = new HashSet<>();
        for (String town : List.of("pueblo", "pueblo_cafetero", "pueblo_costero", "pueblo_desierto", "pueblo_boyacense")) {
            Matcher m = Pattern.compile("\"minecraft:([a-z_]+)\"").matcher(Files.readString(tags.resolve(town + ".json")));
            while (m.find()) {
                assertTrue(biomes.add(m.group(1)), "repetido: " + m.group(1));
            }
        }
        assertTrue(biomes.size() >= 10);
    }

    /** Cada construcción de un grupo necesita su definición, su lista de piezas y sus biomas; si falta algo, el mundo no carga. */
    @Test
    void everyStructureInASetIsComplete() throws IOException {
        Pattern structure = Pattern.compile("\"structure\": \"" + ID + ":([a-z_]+)\"");
        Pattern start = Pattern.compile("\"start_pool\": \"" + ID + ":([a-z_/]+)\"");
        Set<String> placed = new HashSet<>();
        for (Path file : files(DATA.resolve("worldgen/structure_set"), ".json")) {
            for (Matcher m = structure.matcher(Files.readString(file)); m.find(); ) {
                placed.add(m.group(1));
            }
        }
        assertEquals(Set.of("pueblo", "pueblo_cafetero", "pueblo_costero", "pueblo_desierto", "pueblo_boyacense", "finca_cafetera", "trapiche", "capilla", "parador", "caserio", "rancheria", "finca_papera"), placed);
        for (String name : placed) {
            String json = Files.readString(DATA.resolve("worldgen/structure/" + name + ".json"));
            Matcher m = start.matcher(json);
            assertTrue(m.find() && Files.exists(POOLS.resolve(m.group(1) + ".json")), name);
            assertTrue(json.contains("#" + ID + ":has_structure/" + name), name);
            assertTrue(Files.exists(DATA.resolve("tags/worldgen/biome/has_structure/" + name + ".json")), name);
        }
    }

    @Test
    void everySpawnPointHasRoomToStand() throws IOException {
        List<String> blocked = new ArrayList<>();
        for (Path file : files(STRUCTURES, ".nbt")) {
            Map<List<Integer>, Cell> cells = read(file);
            cells.forEach((pos, cell) -> {
                if (cell.block().equals("minecraft:jigsaw") && cell.properties().getStringOr("orientation", "").equals("up_north")) {
                    for (int dy = 1; dy <= 2; dy++) {
                        Cell above = cells.get(List.of(pos.get(0), pos.get(1) + dy, pos.get(2)));
                        if (above != null && !above.block().equals("minecraft:air")) {
                            blocked.add(file + " " + pos + " " + above.block());
                        }
                    }
                }
            });
        }
        assertEquals(List.of(), blocked);
    }

    /** Un cactus se rompe en cuanto algo cambia a su lado si toca un bloque o no está sobre arena. */
    @Test
    void everyCactusStandsAloneOnSand() throws IOException {
        // Sin "": un vecino fuera de la pieza puede ser terreno sólido
        Set<String> soft = Set.of("minecraft:air", "minecraft:dead_bush", "minecraft:short_dry_grass", "minecraft:melon_stem");
        List<String> broken = new ArrayList<>();
        for (Path file : files(STRUCTURES, ".nbt")) {
            Map<List<Integer>, Cell> cells = read(file);
            cells.forEach((pos, cell) -> {
                if (!cell.block().equals("minecraft:cactus")) {
                    return;
                }
                int x = pos.get(0);
                int y = pos.get(1);
                int z = pos.get(2);
                String below = blockAt(cells, x, y - 1, z);
                boolean alone = Stream.of(blockAt(cells, x + 1, y, z), blockAt(cells, x - 1, y, z),
                        blockAt(cells, x, y, z + 1), blockAt(cells, x, y, z - 1)).allMatch(soft::contains);
                if (!alone || !below.equals("minecraft:sand") && !below.equals("minecraft:cactus")) {
                    broken.add(file + " " + pos);
                }
            });
        }
        assertEquals(List.of(), broken);
    }

    /**
     * Recorre a pie cada corral desde sus animales: si se llega al borde de la pieza, se escaparían. Tampoco puede haber
     * un bloque suelto al que subirse, porque desde ahí pasan por encima del muro.
     */
    @Test
    void penAnimalsCannotWalkOut() throws IOException {
        List<String> escapes = new ArrayList<>();
        for (String pen : List.of("desierto/corral", "boyacense/aprisco", "boyacense/ruanas", "camino/finca_papera")) {
            Path file = STRUCTURES.resolve(pen + ".nbt");
            Map<List<Integer>, Cell> cells = read(file);
            CompoundTag root = NbtIo.readCompressed(file, NbtAccounter.unlimitedHeap());
            int width = root.getListOrEmpty("size").getIntOr(0, 0);
            int depth = root.getListOrEmpty("size").getIntOr(2, 0);
            List<int[]> pending = new ArrayList<>();
            for (CompoundTag entity : root.getListOrEmpty("entities").compoundStream().toList()) {
                ListTag at = entity.getListOrEmpty("blockPos");
                pending.add(new int[] {at.getIntOr(0, 0), at.getIntOr(2, 0)});
            }
            assertTrue(!pending.isEmpty(), pen);
            Set<List<Integer>> seen = new HashSet<>();
            while (!pending.isEmpty()) {
                int[] at = pending.removeLast();
                String block = blockAt(cells, at[0], 1, at[1]);
                if (!block.isEmpty() && !block.equals("minecraft:air")) {
                    boolean open = Stream.of(2, 3).map(y -> blockAt(cells, at[0], y, at[1])).allMatch(b -> b.isEmpty() || b.equals("minecraft:air"));
                    if (open && !block.matches(".*(_wall|_fence|_fence_gate|:jigsaw)")) {
                        escapes.add(pen + " " + at[0] + "," + at[1] + " " + block);
                    }
                    continue;
                }
                if (!seen.add(List.of(at[0], at[1]))) {
                    continue;
                }
                if (at[0] <= 0 || at[1] <= 0 || at[0] >= width - 1 || at[1] >= depth - 1) {
                    escapes.add(pen + " " + at[0] + "," + at[1]);
                    continue;
                }
                for (int[] step : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    pending.add(new int[] {at[0] + step[0], at[1] + step[1]});
                }
            }
        }
        assertEquals(List.of(), escapes);
    }

    private static String blockAt(Map<List<Integer>, Cell> cells, int x, int y, int z) {
        Cell cell = cells.get(List.of(x, y, z));
        return cell == null ? "" : cell.block();
    }

    /** Las piezas de un mismo lado de la plaza no se pueden tocar: el juego descarta en silencio la que no cabe. */
    @Test
    void everyBuildingAroundThePlazaFitsBesideTheStreet() throws IOException {
        for (String plaza : List.of("plaza/plaza", "cafetero/plaza", "costero/plaza", "desierto/plaza", "boyacense/plaza")) {
            Map<String, List<int[]>> sides = new HashMap<>();
            for (Map.Entry<List<Integer>, Cell> entry : read(STRUCTURES.resolve(plaza + ".nbt")).entrySet()) {
                Cell cell = entry.getValue();
                String side = cell.properties().getStringOr("orientation", "").replace("_up", "");
                String pool = cell.nbt().getStringOr("pool", "");
                if (!cell.block().equals("minecraft:jigsaw") || !pool.startsWith(ID) || side.equals("up_north")) {
                    continue;
                }
                int at = entry.getKey().get(side.equals("north") || side.equals("south") ? 0 : 2);
                int half = widest(pool.substring(ID.length() + 1)) / 2;
                sides.computeIfAbsent(side, k -> new ArrayList<>()).add(new int[] {at - half, at + half});
            }
            assertEquals(4, sides.size(), plaza);
            sides.forEach((side, spans) -> {
                spans.sort((a, b) -> a[0] - b[0]);
                for (int i = 1; i < spans.size(); i++) {
                    assertTrue(spans.get(i - 1)[1] < spans.get(i)[0], plaza + " " + side + ": se tocan los lotes " + (i - 1) + " y " + i);
                }
            });
        }
    }

    /** Ancho de fachada de la pieza más ancha de una lista. */
    private static int widest(String pool) throws IOException {
        Matcher m = Pattern.compile("\"location\": \"" + ID + ":([a-z_/]+)\"").matcher(Files.readString(POOLS.resolve(pool + ".json")));
        int width = 0;
        while (m.find()) {
            CompoundTag root = NbtIo.readCompressed(STRUCTURES.resolve(m.group(1) + ".nbt"), NbtAccounter.unlimitedHeap());
            width = Math.max(width, root.getListOrEmpty("size").getIntOr(0, 0));
        }
        return width;
    }

    /** Una pieza se une por cualquiera de sus puntas: si una no continuara, la calle se cortaría al azar. */
    @Test
    void streetsContinueFromEveryEnd() throws IOException {
        Map<String, String> streets = Map.of("calles", ID + ":calles", "cafetero/calles", ID + ":cafetero/calles",
                "costero/calles", ID + ":costero/calles", "desierto/calles", ID + ":desierto/calles",
                "boyacense/calles", ID + ":boyacense/calles");
        for (Map.Entry<String, String> town : streets.entrySet()) {
            for (Path file : files(STRUCTURES.resolve(town.getKey()), ".nbt")) {
                if (file.endsWith("final.nbt")) {
                    continue;
                }
                for (Cell cell : read(file).values()) {
                    if (cell.nbt().getStringOr("name", "").startsWith(ID + ":calle")) {
                        assertEquals(town.getValue(), cell.nbt().getStringOr("pool", ""), file.toString());
                    }
                }
            }
        }
    }

    @Test
    void everyAdvancementHasTextsInAllLanguages() throws IOException {
        List<Path> advancements = files(DATA.resolve("advancement"), ".json");
        List<Path> languages = files(Path.of("src/main/resources/assets/" + ID + "/lang"), ".json");
        assertEquals(5, languages.size());
        assertTrue(!advancements.isEmpty());
        for (Path language : languages) {
            String texts = Files.readString(language);
            for (Path file : advancements) {
                String key = "\"advancements." + ID + "." + file.getFileName().toString().replace(".json", "");
                assertTrue(texts.contains(key + ".title\"") && texts.contains(key + ".description\""), language + " " + key);
            }
        }
    }

    private static Map<List<Integer>, Cell> read(Path file) throws IOException {
        CompoundTag root = NbtIo.readCompressed(file, NbtAccounter.unlimitedHeap());
        ListTag palette = root.getListOrEmpty("palette");
        Map<List<Integer>, Cell> cells = new HashMap<>();
        for (CompoundTag block : root.getListOrEmpty("blocks").compoundStream().toList()) {
            CompoundTag state = palette.getCompoundOrEmpty(block.getIntOr("state", -1));
            ListTag pos = block.getListOrEmpty("pos");
            cells.put(List.of(pos.getIntOr(0, 0), pos.getIntOr(1, 0), pos.getIntOr(2, 0)), new Cell(
                    state.getStringOr("id", ""), block.getCompoundOrEmpty("nbt"), state.getCompoundOrEmpty("properties")));
        }
        return cells;
    }

    private static List<Path> files(Path folder, String extension) throws IOException {
        try (Stream<Path> found = Files.walk(folder)) {
            return found.filter(f -> f.toString().endsWith(extension)).toList();
        }
    }
}
