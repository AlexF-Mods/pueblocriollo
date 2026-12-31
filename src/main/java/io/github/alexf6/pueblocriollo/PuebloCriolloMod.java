package io.github.alexf6.pueblocriollo;

import io.github.alexf6.pueblocriollo.worldgen.PortStructure;
import io.github.alexf6.pueblocriollo.worldgen.TownStructure;
import net.fabricmc.api.ModInitializer;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;

public class PuebloCriolloMod implements ModInitializer {

    public static final String MOD_ID = "pueblocriollo";

    @Override
    public void onInitialize() {
        Registry.register(BuiltInRegistries.STRUCTURE_TYPE, Identifier.fromNamespaceAndPath(MOD_ID, "pueblo"), TownStructure.TYPE);
        Registry.register(BuiltInRegistries.STRUCTURE_TYPE, Identifier.fromNamespaceAndPath(MOD_ID, "puerto"), PortStructure.TYPE);
    }
}
