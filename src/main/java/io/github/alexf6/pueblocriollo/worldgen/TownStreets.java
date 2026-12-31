package io.github.alexf6.pueblocriollo.worldgen;

import io.github.alexf6.pueblocriollo.PuebloCriolloMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/**
 * Deja transitables las calles ya colocadas. Las piezas de calle siguen el suelo columna a columna, así que heredan sus
 * escalones y barrancos, y los árboles del bosque crecen encima.
 */
final class TownStreets {

    private static final TagKey<Block> STREETS = TagKey.create(Registries.BLOCK,
            Identifier.fromNamespaceAndPath(PuebloCriolloMod.MOD_ID, "calles"));
    private static final BlockState BRIDGE = Blocks.DARK_OAK_PLANKS.defaultBlockState();
    private static final BlockState VERGE = Blocks.DIRT_PATH.defaultBlockState();

    /** Pilotes del muelle. Su pieza sigue la superficie del agua, así que llegan solo hasta ella. */
    private static final Block PILE = Blocks.STRIPPED_SPRUCE_LOG;
    /** Cuánto se busca un pilote bajo lo más alto de la columna, que puede ser el techo del quiosco, y cuánto se alarga como mucho, en bloques. */
    private static final int PILE_SEARCH = 8;
    private static final int MAX_PILE = 40;

    private static final int MAX_RAMP = 4;
    private static final int MAX_BRIDGE = 12;
    private static final int MIN_BRIDGE_DEPTH = 6;
    /** Ancho de la orilla de tierra, en bloques: lo que se abre la copa de un árbol pequeño. */
    private static final int VERGE_WIDTH = 2;
    /** Altura libre sobre la calle, en bloques: cabe una chiva con su carga. */
    private static final int HEADROOM = 5;
    /** Bloques alrededor del chunk que también se revisan, para que nada se corte en el borde. Máximo 16. */
    private static final int MARGIN = MAX_BRIDGE;

    private TownStreets() {
    }

    /**
     * Se llama una vez por chunk; cuesta O(área revisada), como mucho 40×40 columnas.
     *
     * @param plaza la plaza, cuyos jardines no se tocan
     */
    static void finish(WorldGenLevel level, BoundingBox chunk, BoundingBox town, BoundingBox plaza) {
        int minX = Math.max(chunk.minX() - MARGIN, town.minX());
        int minZ = Math.max(chunk.minZ() - MARGIN, town.minZ());
        int maxX = Math.min(chunk.maxX() + MARGIN, town.maxX());
        int maxZ = Math.min(chunk.maxZ() + MARGIN, town.maxZ());
        if (minX > maxX || minZ > maxZ) {
            return;
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int[][] heights = new int[maxX - minX + 1][maxZ - minZ + 1];
        for (int x = minX; x <= maxX; x++) {
            for (int z = minZ; z <= maxZ; z++) {
                int top = ground(level, pos, x, z);
                heights[x - minX][z - minZ] = level.getBlockState(pos.set(x, top, z)).is(STREETS) ? top : Ramps.NOT_STREET;
            }
        }
        int[][] decks = Ramps.bridge(heights, MAX_BRIDGE, MIN_BRIDGE_DEPTH);
        int[][] ramps = Ramps.smooth(decks, MAX_RAMP);
        for (int x = minX; x <= maxX; x++) {
            for (int z = minZ; z <= maxZ; z++) {
                int row = x - minX;
                int column = z - minZ;
                if (ramps[row][column] != Ramps.NOT_STREET) {
                    raise(level, pos, x, z, heights[row][column], decks[row][column], ramps[row][column]);
                    trimLeaves(level, pos, x, z, ramps[row][column]);
                } else if (!plaza.intersects(x, z, x, z) && Ramps.isNearStreet(heights, row, column, VERGE_WIDTH)) {
                    makeVerge(level, pos, x, z);
                }
            }
        }
    }

    /** Alarga hasta el fondo los pilotes que quedaron sobre el agua. Solo toca su chunk: O(16×16) más lo que alargue. */
    static void sinkPiles(WorldGenLevel level, BoundingBox chunk) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = chunk.minX(); x <= chunk.maxX(); x++) {
            for (int z = chunk.minZ(); z <= chunk.maxZ(); z++) {
                int top = level.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z) - 1;
                int y = top;
                while (y > top - PILE_SEARCH && !level.getBlockState(pos.set(x, y, z)).is(PILE)) {
                    y--;
                }
                BlockState pile = level.getBlockState(pos.set(x, y, z));
                if (!pile.is(PILE)) {
                    continue;
                }
                while (level.getBlockState(pos.set(x, y, z)).is(PILE)) {
                    y--;
                }
                for (int left = MAX_PILE; left > 0 && !level.getFluidState(pos.set(x, y, z)).isEmpty(); left--, y--) {
                    level.setBlock(pos, pile, Block.UPDATE_CLIENTS);
                }
            }
        }
    }

    /** El suelo sin contar hojas: un árbol del chunk vecino puede estar ya sobre la calle. */
    private static int ground(WorldGenLevel level, BlockPos.MutableBlockPos pos, int x, int z) {
        int y = level.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z) - 1;
        while (y > level.getMinY() && (isWildLeaf(level.getBlockState(pos.set(x, y, z))) || level.isEmptyBlock(pos))) {
            y--;
        }
        return y;
    }

    /** El puente es de tablas y queda en el aire; la rampa repite el suelo que había y va rellena. */
    private static void raise(WorldGenLevel level, BlockPos.MutableBlockPos pos, int x, int z, int old, int deck, int top) {
        if (top == old) {
            return;
        }
        BlockState paving = deck > old ? BRIDGE : level.getBlockState(pos.set(x, old, z));
        for (int y = deck > old ? deck : old + 1; y <= top; y++) {
            level.setBlock(pos.set(x, y, z), paving, Block.UPDATE_CLIENTS);
        }
    }

    private static void trimLeaves(WorldGenLevel level, BlockPos.MutableBlockPos pos, int x, int z, int street) {
        for (int y = street + 1; y <= street + HEADROOM; y++) {
            if (isWildLeaf(level.getBlockState(pos.set(x, y, z)))) {
                level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
            }
        }
    }

    /** Sobre tierra pisada no crecen árboles. Donde ya hay una planta se deja el pasto que la sostiene. */
    private static void makeVerge(WorldGenLevel level, BlockPos.MutableBlockPos pos, int x, int z) {
        int top = ground(level, pos, x, z);
        if (level.isEmptyBlock(pos.set(x, top + 1, z)) && level.getBlockState(pos.set(x, top, z)).is(Blocks.GRASS_BLOCK)) {
            level.setBlock(pos, VERGE, Block.UPDATE_CLIENTS);
        }
    }

    private static boolean isWildLeaf(BlockState state) {
        return state.hasProperty(LeavesBlock.PERSISTENT) && !state.getValue(LeavesBlock.PERSISTENT);
    }
}
