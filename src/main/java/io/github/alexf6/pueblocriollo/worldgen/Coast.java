package io.github.alexf6.pueblocriollo.worldgen;

import java.util.function.IntBinaryOperator;

/** Decide si un pueblo cabe en una orilla: mar hondo al frente y tierra detrás. Lógica pura. */
public final class Coast {

    /** Separación entre medidas, en bloques. */
    private static final int STEP = 8;
    /** Tramo al frente donde debe haber agua para el muelle, y profundidad mínima, en bloques. */
    private static final int SEA_START = 28;
    private static final int SEA_END = 60;
    private static final int MIN_DEPTH = 3;
    /** Medidas del frente que pueden ser playa o bajo; las dos últimas deben ser mar. */
    private static final int MAX_SHALLOWS = 2;
    /** Hasta dónde debe haber tierra detrás de la plaza, y distancia a cada costado, en bloques. */
    private static final int LAND_END = 48;
    private static final int SIDE = 24;

    private Coast() {
    }

    /**
     * Revisa una orientación. Se detiene en el primer fallo; mide como mucho 14 columnas.
     *
     * @param ground  altura del fondo o del suelo sobre el nivel del mar, en bloques, según (costado, frente): el frente
     *                crece hacia el mar
     * @param maxStep desnivel máximo tierra adentro entre dos medidas a 8 bloques
     */
    public static boolean isPort(IntBinaryOperator ground, int maxStep) {
        int previous = ground.applyAsInt(0, 0);
        if (previous < 0) {
            return false;
        }
        int shallows = 0;
        for (int front = SEA_END; front >= SEA_START; front -= STEP) {
            if (ground.applyAsInt(0, front) > -MIN_DEPTH && (++shallows > MAX_SHALLOWS || front > SEA_END - 2 * STEP)) {
                return false;
            }
        }
        for (int back = STEP; back <= LAND_END; back += STEP) {
            int here = ground.applyAsInt(0, -back);
            if (here < 0 || Math.abs(here - previous) > maxStep) {
                return false;
            }
            previous = here;
        }
        return ground.applyAsInt(-SIDE, 0) >= -1 || ground.applyAsInt(SIDE, 0) >= -1;
    }
}
