package io.github.alexf6.pueblocriollo.worldgen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.function.IntBinaryOperator;
import org.junit.jupiter.api.Test;

class TerrainTest {

    private static boolean gentle(IntBinaryOperator height) {
        return Terrain.isGentle(height, 100, -200, 48, 12, 4, 10);
    }

    @Test
    void flatAndGentleSlopesAreAccepted() {
        assertTrue(gentle((x, z) -> 64));
        assertTrue(gentle((x, z) -> 64 + (x - 100) / 12), "sube 1 cada 12 bloques");
    }

    @Test
    void cliffsAreRejectedInBothDirections() {
        assertFalse(gentle((x, z) -> x < 130 ? 64 : 69));
        assertFalse(gentle((x, z) -> z < -230 ? 69 : 64));
        assertTrue(gentle((x, z) -> x < 130 ? 64 : 68), "justo en el límite");
    }

    @Test
    void aLongSlopeIsRejectedByItsTotalRise() {
        assertFalse(gentle((x, z) -> 64 + (x - 100) / 4));
    }

    @Test
    void groundOutsideTheRadiusDoesNotMatter() {
        assertTrue(gentle((x, z) -> Math.abs(x - 100) > 48 || Math.abs(z + 200) > 48 ? 200 : 64));
    }

    @Test
    void itStopsAtTheFirstFailure() {
        int[] calls = {0};
        assertFalse(gentle((x, z) -> calls[0]++ == 0 ? 64 : 100));
        assertEquals(2, calls[0]);
    }

    @Test
    void anImpossibleStepIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> Terrain.isGentle((x, z) -> 0, 0, 0, 48, 0, 4, 10));
    }

    @Test
    void aStepInAnyStreetIsRejected() {
        assertTrue(streets((x, z) -> 64));
        assertTrue(streets((x, z) -> 64 + Math.abs(x) / 2), "sube 2 cada 4 bloques, justo en el límite");
        assertFalse(streets((x, z) -> x > 25 ? 67 : 64));
        assertFalse(streets((x, z) -> x < -25 ? 61 : 64));
        assertFalse(streets((x, z) -> z > 25 ? 67 : 64));
        assertFalse(streets((x, z) -> z < -25 ? 61 : 64));
    }

    @Test
    void onlyTheStreetsAreMeasured() {
        assertTrue(streets((x, z) -> x != 0 && z != 0 ? 200 : 64), "fuera de las calles");
        assertTrue(streets((x, z) -> Math.abs(x + z) < 16 || Math.abs(x + z) > 40 ? 200 : 64), "plaza y afueras");
        assertThrows(IllegalArgumentException.class, () -> Terrain.areStreetsGentle((x, z) -> 0, 0, 0, 16, 40, 0, 2));
    }

    private static boolean streets(IntBinaryOperator height) {
        return Terrain.areStreetsGentle(height, 0, 0, 16, 40, 4, 2);
    }
}
