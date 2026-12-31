package io.github.alexf6.pueblocriollo.worldgen;

import java.util.function.IntBinaryOperator;

/** Decide si un terreno es lo bastante parejo para un pueblo. Lógica pura: las alturas llegan como función. */
public final class Terrain {

    private static final int[][] STREETS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private Terrain() {
    }

    /**
     * Mide las alturas en una cuadrícula alrededor del centro y se detiene en el primer fallo. O((2·radius/step + 1)²).
     *
     * @param height  altura del suelo en (x, z), en bloques
     * @param radius  distancia del centro al borde de la cuadrícula, en bloques
     * @param step    separación entre medidas, en bloques; mayor que 0
     * @param maxStep desnivel máximo entre dos medidas vecinas, en bloques
     * @param maxRise desnivel máximo entre cualquier medida y el centro, en bloques
     */
    public static boolean isGentle(IntBinaryOperator height, int x, int z, int radius, int step, int maxStep, int maxRise) {
        if (step <= 0) {
            throw new IllegalArgumentException("step debe ser mayor que 0: " + step);
        }
        int center = height.applyAsInt(x, z);
        int side = 2 * (radius / step) + 1;
        int start = -(radius / step) * step;
        int[] previousRow = new int[side];
        for (int row = 0; row < side; row++) {
            int previous = 0;
            for (int column = 0; column < side; column++) {
                int here = height.applyAsInt(x + start + column * step, z + start + row * step);
                if (Math.abs(here - center) > maxRise
                        || column > 0 && Math.abs(here - previous) > maxStep
                        || row > 0 && Math.abs(here - previousRow[column]) > maxStep) {
                    return false;
                }
                previous = here;
                previousRow[column] = here;
            }
        }
        return true;
    }

    /**
     * Mide las cuatro calles rectas que salen del centro y se detiene en el primer escalón. O(4·(to − from)/step).
     *
     * @param height  altura del suelo en (x, z), en bloques
     * @param from    distancia del centro a la que empieza la calle, en bloques
     * @param to      distancia del centro a la que se deja de medir, en bloques
     * @param step    separación entre medidas, en bloques; mayor que 0
     * @param maxStep desnivel máximo entre dos medidas seguidas, en bloques
     */
    public static boolean areStreetsGentle(IntBinaryOperator height, int x, int z, int from, int to, int step, int maxStep) {
        if (step <= 0) {
            throw new IllegalArgumentException("step debe ser mayor que 0: " + step);
        }
        for (int[] way : STREETS) {
            int previous = height.applyAsInt(x + way[0] * from, z + way[1] * from);
            for (int distance = from + step; distance <= to; distance += step) {
                int here = height.applyAsInt(x + way[0] * distance, z + way[1] * distance);
                if (Math.abs(here - previous) > maxStep) {
                    return false;
                }
                previous = here;
            }
        }
        return true;
    }
}
