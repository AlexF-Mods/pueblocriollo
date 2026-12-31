package io.github.alexf6.pueblocriollo.worldgen;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class RampsTest {

    private static final int X = Ramps.NOT_STREET;

    private static int[] row(int... heights) {
        return Ramps.smooth(new int[][] {heights}, 4)[0];
    }

    @Test
    void walkableStreetsStayTheSame() {
        assertArrayEquals(new int[] {64, 65, 66, 65, 65}, row(64, 65, 66, 65, 65));
        assertArrayEquals(new int[] {}, row());
    }

    @Test
    void aStepBecomesARampOnItsLowSide() {
        assertArrayEquals(new int[] {64, 64, 65, 66, 66}, row(64, 64, 64, 66, 66));
        assertArrayEquals(new int[] {66, 65, 64, 64}, row(66, 64, 64, 64));
        assertArrayEquals(new int[] {1, 2, 3, 4, 5}, row(0, 0, 0, 0, 5));
    }

    @Test
    void raisingAColumnDoesNotLeaveANewStepBehind() {
        assertArrayEquals(new int[] {0, 1, 2, 3, 4}, row(0, 0, 1, 3, 4));
    }

    @Test
    void noColumnRisesMoreThanTheLimit() {
        assertArrayEquals(new int[] {1, 2, 3, 4, 20}, row(0, 0, 0, 0, 20));
    }

    @Test
    void whatIsNotStreetIsIgnored() {
        assertArrayEquals(new int[] {64, X, 70}, row(64, X, 70));
    }

    @Test
    void bothDirectionsCountAndTheInputIsNotModified() {
        int[][] heights = {{3, 3}, {0, 0}, {0, X}};
        assertArrayEquals(new int[][] {{3, 3}, {2, 2}, {1, X}}, Ramps.smooth(heights, 4));
        assertArrayEquals(new int[][] {{3, 3}, {0, 0}, {0, X}}, heights);
    }

    private static int[] bridge(int... heights) {
        return Ramps.bridge(new int[][] {heights}, 4, 6)[0];
    }

    @Test
    void aRavineIsBridgedAtItsLowerEdge() {
        assertArrayEquals(new int[] {64, 64, 64, 64, 66}, bridge(64, 37, 36, 38, 66));
        int[][] across = {{64, 64}, {30, 30}, {64, 64}};
        assertArrayEquals(new int[][] {{64, 64}, {64, 64}, {64, 64}}, Ramps.bridge(across, 4, 6));
        assertArrayEquals(new int[] {30, 30}, across[1], "la entrada no cambia");
    }

    @Test
    void shallowWideOrOpenGapsStayTheSame() {
        assertArrayEquals(new int[] {64, 59, 64}, bridge(64, 59, 64));
        assertArrayEquals(new int[] {64, 30, 30, 30, 30, 30, 30, 30, 30, 64}, bridge(64, 30, 30, 30, 30, 30, 30, 30, 30, 64));
        assertArrayEquals(new int[] {64, 30, 30}, bridge(64, 30, 30), "una ladera no es un hueco");
        assertArrayEquals(new int[] {64, X, 30, 64}, bridge(64, X, 30, 64));
    }

    @Test
    void nearbyStreetsAreFoundAlsoInDiagonal() {
        int[][] heights = {{64, X, X, X}, {X, X, X, X}, {X, X, X, X}, {X, X, X, X}};
        assertTrue(Ramps.isNearStreet(heights, 0, 0, 0));
        assertTrue(Ramps.isNearStreet(heights, 2, 2, 2));
        assertFalse(Ramps.isNearStreet(heights, 0, 3, 2));
        assertFalse(Ramps.isNearStreet(heights, 3, 0, 2));
    }
}
