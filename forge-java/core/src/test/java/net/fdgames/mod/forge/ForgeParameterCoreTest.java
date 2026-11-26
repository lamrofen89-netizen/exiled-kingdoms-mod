package net.fdgames.mod.forge;

public final class ForgeParameterCoreTest {
    public static void main(String[] args) {
        eq("Броня: 5 (+1)[]", ForgeParameterCore.describe(4, false, 0, 0, 0, 1, false), "armor");
        eq("Броня: 5[]", ForgeParameterCore.describe(4, false, 0, 0, 0, 1, true), "armor preview");
        eq("[BLACK]Урон: 3-8 (+1)[]", ForgeParameterCore.describe(0, true, 2, 7, 0, 1, false), "weapon range");
        eq("[BLACK]Урон: 3-8[]", ForgeParameterCore.describe(0, true, 2, 7, 0, 1, true), "weapon range preview");
        eq("Броня: 5 (+1)\n[BLACK]Урон: 3-8 (+1)[]", ForgeParameterCore.describe(4, true, 2, 7, 0, 1, false), "armor and weapon");
        eq("[BLACK]Урон: 6 (+1)[]", ForgeParameterCore.describe(0, false, 0, 0, 5, 1, false), "damage bonus");
        eq("Нет параметров\nдля улучшения[]", ForgeParameterCore.describe(0, false, 0, 0, 0, 1, false), "none");
        eq("Броня: 5 (+1)[]", ForgeParameterCore.describe(4, true, -1, 0, 0, 1, false), "invalid weapon fallback");
        System.out.println("ForgeParameterCoreTest: PASS");
    }

    private static void eq(String expected, String actual, String label) {
        if (!expected.equals(actual)) throw new AssertionError(label + " expected=" + expected + " actual=" + actual);
    }
}
