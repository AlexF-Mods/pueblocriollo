package io.github.alexf6.pueblocriollo.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Optional;
import java.util.function.IntBinaryOperator;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.WorldgenRandom;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.PiecesContainer;
import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;

/**
 * Pueblo jigsaw que mira al mar: el norte de su plaza queda hacia el agua. Las playas son franjas angostas, así que busca
 * la orilla en los chunks vecinos. Lleva los campos de {@code minecraft:jigsaw} más {@code max_step}.
 */
public final class PortStructure extends Structure {

    public static final MapCodec<PortStructure> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            settingsCodec(instance),
            JigsawStructure.CODEC.forGetter(town -> town.jigsaw),
            Codec.intRange(0, 64).fieldOf("max_step").forGetter(town -> town.maxStep)
    ).apply(instance, PortStructure::new));
    public static final StructureType<PortStructure> TYPE = () -> CODEC;

    /** Chunks a cada lado donde se busca la orilla. Con esto y 78 bloques de radio, el pueblo no pasa de 8 chunks. */
    private static final int SEARCH = 2;
    /** Distancia de la esquina de la plaza a su centro, en bloques. */
    private static final int PLAZA_CENTER = 16;
    /** Intentos para que el azar dé una rotación; fallar 64 veces con una probabilidad de 3/4 es casi imposible. */
    private static final int MAX_ROLLS = 64;

    private final JigsawStructure jigsaw;
    private final int maxStep;

    private PortStructure(StructureSettings settings, JigsawStructure jigsaw, int maxStep) {
        super(settings);
        this.jigsaw = jigsaw;
        this.maxStep = maxStep;
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        for (int dx = -SEARCH; dx <= SEARCH; dx++) {
            for (int dz = -SEARCH; dz <= SEARCH; dz++) {
                ChunkPos chunk = new ChunkPos(context.chunkPos().x() + dx, context.chunkPos().z() + dz);
                for (Rotation rotation : Rotation.values()) {
                    if (isPort(context, chunk, rotation)) {
                        return jigsaw.findGenerationPoint(turned(context, chunk, rotation));
                    }
                }
            }
        }
        return Optional.empty();
    }

    private boolean isPort(GenerationContext context, ChunkPos chunk, Rotation rotation) {
        Direction sea = rotation.rotate(Direction.NORTH);
        Direction side = sea.getClockWise();
        // La plaza gira sobre su esquina, así que su centro queda atrás del mar y a la derecha
        int x = chunk.getMinBlockX() + PLAZA_CENTER * (side.getStepX() - sea.getStepX());
        int z = chunk.getMinBlockZ() + PLAZA_CENTER * (side.getStepZ() - sea.getStepZ());
        int seaLevel = context.chunkGenerator().getSeaLevel();
        Holder<Biome> biome = context.biomeResolver().getNoiseBiome(
                QuartPos.fromBlock(x), QuartPos.fromBlock(seaLevel), QuartPos.fromBlock(z));
        if (!context.validBiome().test(biome)) {
            return false;
        }
        IntBinaryOperator ground = (right, front) -> context.chunkGenerator().getFirstFreeHeight(
                x + side.getStepX() * right + sea.getStepX() * front, z + side.getStepZ() * right + sea.getStepZ() * front,
                Heightmap.Types.OCEAN_FLOOR_WG, context.heightAccessor(), context.randomState()) - seaLevel;
        return Coast.isPort(ground, maxStep);
    }

    /** El mismo contexto en otro chunk, con un azar cuya primera tirada, la que usa jigsaw para girar, da {@code wanted}. */
    private static GenerationContext turned(GenerationContext context, ChunkPos chunk, Rotation wanted) {
        WorldgenRandom random = new WorldgenRandom(new LegacyRandomSource(0L));
        for (int roll = 0; roll < MAX_ROLLS; roll++) {
            random.setLargeFeatureSeed(context.seed() + roll, chunk.x(), chunk.z());
            if (Rotation.getRandom(random) == wanted) {
                random.setLargeFeatureSeed(context.seed() + roll, chunk.x(), chunk.z());
                break;
            }
        }
        return new GenerationContext(context.registryAccess(), context.chunkGenerator(), context.biomeSource(),
                context.climateSampler(), context.biomeResolver(), context.randomState(), context.structureTemplateManager(),
                random, context.seed(), chunk, context.heightAccessor(), context.validBiome());
    }

    @Override
    public void afterPlace(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random,
            BoundingBox chunk, ChunkPos chunkPos, PiecesContainer pieces) {
        TownStreets.finish(level, chunk, pieces.calculateBoundingBox(), pieces.pieces().getFirst().getBoundingBox());
        TownStreets.sinkPiles(level, chunk);
    }

    @Override
    public StructureType<?> type() {
        return TYPE;
    }
}
