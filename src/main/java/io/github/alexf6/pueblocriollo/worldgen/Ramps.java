package io.github.alexf6.pueblocriollo.worldgen;

/** Tiende puentes y rampas en las calles para que un vehículo las recorra. Lógica pura: trabaja sobre una cuadrícula de alturas. */
public final class Ramps {

    /** Marca las columnas que no son calle: no se tocan ni cuentan como vecinas. */
    public static final int NOT_STREET = Integer.MIN_VALUE / 2;

    private Ramps() {
    }

    /**
     * Sube las columnas bajas junto a cada escalón hasta que ninguna vecina quede más de un bloque por encima, que es lo
     * que sube un vehículo. Nunca baja una columna. Repite pasadas hasta que
     * nada cambia: O(filas·columnas) cada una, y termina porque ninguna columna sube más de {@code maxRaise}.
     *
     * @param heights  altura de cada columna, en bloques, o {@link #NOT_STREET}; no se modifica
     * @param maxRaise bloques que puede subir como mucho una columna; un escalón mayor de {@code maxRaise + 1} no se quita
     * @return las alturas nuevas, del mismo tamaño
     */
    public static int[][] smooth(int[][] heights, int maxRaise) {
        int[][] current = heights;
        boolean changed = true;
        while (changed) {
            changed = false;
            int[][] next = new int[current.length][];
            for (int row = 0; row < current.length; row++) {
                next[row] = current[row].clone();
                for (int column = 0; column < current[row].length; column++) {
                    int here = current[row][column];
                    if (here == NOT_STREET) {
                        continue;
                    }
                    int wanted = Math.min(highestNeighbour(current, row, column) - 1, heights[row][column] + maxRaise);
                    if (here < wanted) {
                        next[row][column] = wanted;
                        changed = true;
                    }
                }
            }
            current = next;
        }
        return current;
    }

    /**
     * Sube las columnas de un hueco estrecho y hondo, como un barranco, hasta el borde más bajo de los dos lados.
     * Mira en las dos direcciones de la cuadrícula. O(filas·columnas·maxWidth).
     *
     * @param heights  altura de cada columna, en bloques, o {@link #NOT_STREET}; no se modifica
     * @param maxWidth distancia máxima de una columna del hueco a cada borde, en bloques
     * @param minDepth profundidad desde la que hace falta un puente, en bloques; lo menos hondo queda como está
     * @return las alturas nuevas, del mismo tamaño
     */
    public static int[][] bridge(int[][] heights, int maxWidth, int minDepth) {
        int[][] bridged = new int[heights.length][];
        for (int row = 0; row < heights.length; row++) {
            bridged[row] = heights[row].clone();
            for (int column = 0; column < heights[row].length; column++) {
                int here = heights[row][column];
                if (here == NOT_STREET) {
                    continue;
                }
                int deck = Math.max(
                        Math.min(highest(heights, row, column, 1, 0, maxWidth), highest(heights, row, column, -1, 0, maxWidth)),
                        Math.min(highest(heights, row, column, 0, 1, maxWidth), highest(heights, row, column, 0, -1, maxWidth)));
                if (deck - here >= minDepth) {
                    bridged[row][column] = deck;
                }
            }
        }
        return bridged;
    }

    /** La calle más alta en una dirección, sin pasar de donde la calle se corta. */
    private static int highest(int[][] heights, int row, int column, int rowStep, int columnStep, int maxWidth) {
        int highest = NOT_STREET;
        for (int distance = 1; distance <= maxWidth; distance++) {
            int height = at(heights, row + distance * rowStep, column + distance * columnStep);
            if (height == NOT_STREET) {
                break;
            }
            highest = Math.max(highest, height);
        }
        return highest;
    }

    /** Si hay calle a {@code distance} columnas o menos, también en diagonal. O(distance²). */
    public static boolean isNearStreet(int[][] heights, int row, int column, int distance) {
        for (int r = row - distance; r <= row + distance; r++) {
            for (int c = column - distance; c <= column + distance; c++) {
                if (at(heights, r, c) != NOT_STREET) {
                    return true;
                }
            }
        }
        return false;
    }

    private static int highestNeighbour(int[][] heights, int row, int column) {
        return Math.max(Math.max(at(heights, row - 1, column), at(heights, row + 1, column)),
                Math.max(at(heights, row, column - 1), at(heights, row, column + 1)));
    }

    private static int at(int[][] heights, int row, int column) {
        return row < 0 || row >= heights.length || column < 0 || column >= heights[row].length
                ? NOT_STREET : heights[row][column];
    }
}
