package io.github.alexf6.pueblocriollo.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.feature.LakeFeature;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Evita los pozos de lava junto a los pueblos. El juego los pone antes que las estructuras y ni los datapacks ni Fabric
 * permiten condicionarlos, así que hace falta este mixin. Solo afecta a las estructuras de la etiqueta.
 */
@Mixin(LakeFeature.class)
public abstract class LakeFeatureMixin {

    @Unique
    private static final TagKey<Structure> PUEBLOCRIOLLO$NO_LAKES = TagKey.create(
            Registries.STRUCTURE, Identifier.fromNamespaceAndPath("pueblocriollo", "no_lakes"));
    /** Medio pozo (8 bloques) más un margen para que la lava no llegue a las casas. */
    @Unique
    private static final int PUEBLOCRIOLLO$MARGIN = 16;

    /** O(piezas del pueblo), y solo en los chunks que toca uno. */
    @Inject(method = "place", at = @At("HEAD"), cancellable = true)
    private void pueblocriollo$keepAwayFromTowns(WorldGenLevel level, ChunkGenerator generator, RandomSource random,
            BlockPos pos, CallbackInfoReturnable<Boolean> cir) {
        if (!(level instanceof WorldGenRegion region)) {
            return;
        }
        Registry<Structure> structures = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        StructureManager manager = level.getLevel().structureManager().forWorldGenRegion(region);
        BoundingBox lake = new BoundingBox(pos).inflatedBy(PUEBLOCRIOLLO$MARGIN);
        boolean nearTown = manager.startsForStructure(
                        SectionPos.blockToSectionCoord(pos.getX()), SectionPos.blockToSectionCoord(pos.getZ()),
                        structure -> structures.wrapAsHolder(structure).is(PUEBLOCRIOLLO$NO_LAKES))
                .stream()
                .flatMap(start -> start.getPieces().stream())
                .anyMatch(piece -> piece.getBoundingBox().intersects(lake));
        if (nearTown) {
            cir.setReturnValue(false);
        }
    }
}
