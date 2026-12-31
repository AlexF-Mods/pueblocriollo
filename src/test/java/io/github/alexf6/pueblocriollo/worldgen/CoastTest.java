package io.github.alexf6.pueblocriollo.worldgen;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.function.IntBinaryOperator;
import org.junit.jupiter.api.Test;

class CoastTest {

    /** Playa plana con la orilla a 12 bloques del centro y mar de 8 de fondo. */
    private static final IntBinaryOperator BEACH = (side, front) -> front > 12 ? -8 : 1;

    private static boolean port(IntBinaryOperator ground) {
        return Coast.isPort(ground, 6);
    }

    @Test
    void aFlatBeachFacingTheSeaIsAPort() {
        assertTrue(port(BEACH));
        assertFalse(port((side, front) -> BEACH.applyAsInt(side, -front)), "de espaldas al mar");
        assertFalse(port((side, front) -> BEACH.applyAsInt(front, side)), "de costado al mar");
    }

    @Test
    void thePierNeedsDeepWaterAtItsEnd() {
        assertFalse(port((side, front) -> front > 12 ? -2 : 1), "agua baja");
        assertTrue(port((side, front) -> front > 36 ? -8 : 1), "playa ancha");
        assertFalse(port((side, front) -> front > 44 ? -8 : 1), "playa demasiado ancha");
        assertFalse(port((side, front) -> front > 56 ? 1 : BEACH.applyAsInt(side, front)), "hay otra orilla al frente");
    }

    @Test
    void theLandBehindMustBeDryAndGentle() {
        assertFalse(port((side, front) -> front < -30 ? -5 : BEACH.applyAsInt(side, front)), "es una isla angosta");
        assertFalse(port((side, front) -> front < -10 ? 8 : BEACH.applyAsInt(side, front)), "acantilado");
        assertTrue(port((side, front) -> front < 0 ? 1 - front / 8 * 6 : BEACH.applyAsInt(side, front)), "justo en el límite");
        assertFalse(port((side, front) -> front == 0 && side == 0 ? -1 : BEACH.applyAsInt(side, front)), "el centro está en el agua");
    }

    @Test
    void oneSideMayBeWaterButNotBoth() {
        assertTrue(port((side, front) -> side > 10 ? -8 : BEACH.applyAsInt(side, front)));
        assertTrue(port((side, front) -> side < -10 ? -8 : BEACH.applyAsInt(side, front)));
        assertFalse(port((side, front) -> Math.abs(side) > 10 ? -8 : BEACH.applyAsInt(side, front)));
    }
}
