package io.github.alexf6.pueblocriollo.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Optional;
import java.util.function.IntBinaryOperator;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.PiecesContainer;
import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;

/**
 * Estructura jigsaw que solo aparece en terreno parejo. Lleva los mismos campos que {@code minecraft:jigsaw} más
 * {@code max_step}, {@code max_rise} y {@code max_street_step}. En una ladera, vanilla solo aplana junto a cada casa y las calles quedan cortadas
 * por barrancos.
 */
public final class TownStructure extends Structure {

    public static final MapCodec<TownStructure> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            settingsCodec(instance),
            JigsawStructure.CODEC.forGetter(town -> town.jigsaw),
            Codec.intRange(0, 64).fieldOf("max_step").forGetter(town -> town.maxStep),
            Codec.intRange(0, 128).fieldOf("max_rise").forGetter(town -> town.maxRise),
            Codec.intRange(0, 64).fieldOf("max_street_step").forGetter(town -> town.maxStreetStep)
    ).apply(instance, TownStructure::new));
    public static final StructureType<TownStructure> TYPE = () -> CODEC;

    /** Bloques desde el centro de la plaza: abarca la plaza y los edificios que la rodean. */
    private static final int RADIUS = 36;
    private static final int STEP = 12;
    /** Tramo de calle que se mide más fino, para que un vehículo pueda subir: del borde de la plaza a la primera casa. */
    private static final int STREET_START = 16;
    private static final int STREET_END = 40;
    private static final int STREET_STEP = 4;

    private final JigsawStructure jigsaw;
    private final int maxStep;
    private final int maxRise;
    private final int maxStreetStep;

    private TownStructure(StructureSettings settings, JigsawStructure jigsaw, int maxStep, int maxRise,
            int maxStreetStep) {
        super(settings);
        this.jigsaw = jigsaw;
        this.maxStep = maxStep;
        this.maxRise = maxRise;
        this.maxStreetStep = maxStreetStep;
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        // El bioma va primero porque es barato; medir alturas cuesta hasta 77 columnas de ruido
        return jigsaw.findGenerationPoint(context).filter(context::isValidBiome).filter(stub -> isGentle(context, stub.position()));
    }

    private boolean isGentle(GenerationContext context, BlockPos center) {
        IntBinaryOperator height = (x, z) -> context.chunkGenerator().getFirstFreeHeight(
                x, z, Heightmap.Types.WORLD_SURFACE_WG, context.heightAccessor(), context.randomState());
        return Terrain.isGentle(height, center.getX(), center.getZ(), RADIUS, STEP, maxStep, maxRise)
                && Terrain.areStreetsGentle(height, center.getX(), center.getZ(),
                        STREET_START, STREET_END, STREET_STEP, maxStreetStep);
    }

    @Override
    public void afterPlace(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random,
            BoundingBox chunk, ChunkPos chunkPos, PiecesContainer pieces) {
        TownStreets.finish(level, chunk, pieces.calculateBoundingBox(), pieces.pieces().getFirst().getBoundingBox());
    }

    @Override
    public StructureType<?> type() {
        return TYPE;
    }
}
