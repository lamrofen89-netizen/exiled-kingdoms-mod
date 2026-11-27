package net.fdgames.mod.itemmanager;

public final class ItemManagerStateCoreTest {
    private static int checks;
    private static void check(boolean ok, String msg) { checks++; if (!ok) throw new AssertionError(msg); }
    public static void main(String[] args) {
        ItemManagerStateCore c = new ItemManagerStateCore();
        Object a = new Object(), b = new Object();
        check(c.getInstanceIdIfExists(a, 2, 100, true) == 0L, "read does not create");
        check(c.getRecordAtSlot(a, 2) == null, "empty after read");
        long id1 = c.getInstanceId(a, 2, 100, true), id2 = c.getInstanceId(a, 3, 100, true);
        check(id1 > 0 && id2 > id1 && id1 != id2, "duplicate itemId unique IDs");
        check(c.getInstanceId(a, 4, 101, false) == 0L, "ineligible no ID");
        check(c.getRecordAtSlot(a, 4) == null, "ineligible no record");
        c.getInstanceId(a, 6, 102, true);
        check(c.getRecordAtSlot(a, 6) != null, "record exists before invalid-item check");
        check(c.getInstanceId(a, 6, 0, true) == 0L, "non-positive itemId rejected");
        check(c.getRecordAtSlot(a, 6) != null, "non-positive itemId does not clear record");
        check(c.getInstanceIdIfExists(a, 6, 102, false) == 0L, "ineligible read rejected");
        check(c.getRecordAtSlot(a, 6) == null, "ineligible read clears slot");
        check(c.getRecordIfExists(a, 2, 999, true) == null, "mismatch read null");
        check(c.getInstanceIdIfExists(a, 2, 100, true) == id1, "mismatch read preserves old");
        long id3 = c.getInstanceId(a, 2, 999, true);
        check(id3 == 3L, "create mismatch replaces with next ID");
        check(c.getInstanceIdIfExists(a, 2, 999, true) == id3, "replacement readable");
        c.getInstanceId(a, 2, 100, true);
        c.setStatus(a, 2, 100, true, "TEST", 7, 0);
        check(c.hasStatus(a, 2, 100, true, "TEST"), "status present");
        check(c.getStatusValue(a, 2, 100, true, "TEST") == 7, "value");
        check(c.isStatusActive(a, 2, 100, true, "TEST", 99), "permanent active");
        c.setStatus(a, 2, 100, true, "TIMED", 4, 100);
        check(c.isStatusActive(a, 2, 100, true, "TIMED", 99), "before expiry");
        check(!c.isStatusActive(a, 2, 100, true, "TIMED", 100), "expiry boundary");
        check(c.getStatusValue(a, 2, 100, true, "TIMED") == 4, "expired value retained");
        c.removeStatus(a, 2, 100, true, "TEST");
        check(!c.hasStatus(a, 2, 100, true, "TEST"), "remove status");
        c.moveSlot(a, 2, 5);
        check(c.getRecordAtSlot(a, 2) == null, "move source empty");
        long moved = c.getInstanceIdIfExists(a, 5, 100, true);
        check(moved > 0, "move preserves ID");
        c.swapSlots(a, 5, 3);
        check(c.getInstanceIdIfExists(a, 3, 100, true) == moved, "swap A");
        check(c.getInstanceIdIfExists(a, 5, 100, true) == id2, "swap B");
        long displaced = c.getInstanceId(b, 8, 777, true);
        c.transferSlot(a, 3, b, 8);
        check(c.getInstanceIdIfExists(a, 3, 100, true) == 0, "transfer source cleared");
        check(c.getInstanceIdIfExists(b, 8, 100, true) == moved, "transfer ID preserved");
        check(c.getInstanceIdIfExists(b, 8, 777, true) == 0, "destination record displaced");
        check(displaced != moved, "destination had a distinct old identity");
        c.clearSlot(b, 8); check(c.getRecordAtSlot(b, 8) == null, "clear slot");

        // Validated transfer: source identity must match expected itemId.
        Object ownerC = new Object(), ownerD = new Object();
        long vId = c.getInstanceId(ownerC, 1, 500, true);
        c.setStatus(ownerC, 1, 500, true, "KEEP", 9, 0);
        check(!c.transferSlotIfMatches(ownerC, 1, 501, ownerD, 2, 0), "validated transfer rejects source itemId mismatch");
        check(c.getInstanceIdIfExists(ownerC, 1, 500, true) == vId, "source identity remains after mismatch");
        check(!c.transferSlotIfMatches(ownerC, 9, 500, ownerD, 2, 0), "validated transfer rejects missing source record");
        check(c.transferSlotIfMatches(ownerC, 1, 500, ownerD, 2, 0), "validated transfer into empty destination succeeds");
        check(c.getInstanceIdIfExists(ownerC, 1, 500, true) == 0L, "validated transfer clears source");
        check(c.getInstanceIdIfExists(ownerD, 2, 500, true) == vId, "validated transfer preserves InstanceId");
        check(c.hasStatus(ownerD, 2, 500, true, "KEEP"), "validated transfer preserves status");

        long source2 = c.getInstanceId(ownerC, 3, 600, true);
        long occupied = c.getInstanceId(ownerD, 4, 600, true);
        check(!c.transferSlotIfMatches(ownerC, 3, 600, ownerD, 4, 600), "matching destination record is occupied");
        check(c.getInstanceIdIfExists(ownerC, 3, 600, true) == source2, "occupied failure preserves source");
        check(c.getInstanceIdIfExists(ownerD, 4, 600, true) == occupied, "occupied failure preserves destination");

        long source3 = c.getInstanceId(ownerC, 5, 700, true);
        long stale = c.getInstanceId(ownerD, 6, 701, true);
        check(!c.transferSlotIfMatches(ownerC, 5, 700, ownerD, 6, 702), "stale destination rejected if physical ID differs");
        check(c.getInstanceIdIfExists(ownerD, 6, 701, true) == stale, "failed stale validation preserves destination record");
        check(c.transferSlotIfMatches(ownerC, 5, 700, ownerD, 6, 700), "stale destination replaced when physical ID confirms source item");
        check(c.getInstanceIdIfExists(ownerD, 6, 700, true) == source3, "stale replacement preserves source identity");

        // Validated cross-owner swap: matching records move; stale mismatches clear.
        Object ownerE = new Object(), ownerF = new Object();
        long eId = c.getInstanceId(ownerE, 10, 800, true);
        long fId = c.getInstanceId(ownerF, 20, 900, true);
        c.swapSlotsAcrossOwnersValidated(ownerE, 10, 800, ownerF, 20, 900);
        check(c.getInstanceIdIfExists(ownerE, 10, 900, true) == fId, "validated swap moves destination record to source");
        check(c.getInstanceIdIfExists(ownerF, 20, 800, true) == eId, "validated swap moves source record to destination");

        long staleE = c.getInstanceId(ownerE, 11, 801, true);
        long goodF = c.getInstanceId(ownerF, 21, 901, true);
        c.swapSlotsAcrossOwnersValidated(ownerE, 11, 999, ownerF, 21, 901);
        check(c.getInstanceIdIfExists(ownerE, 11, 901, true) == goodF, "validated swap moves matching destination record to source");
        check(c.getRecordAtSlot(ownerF, 21) == null, "validated swap clears mismatched source record");
        check(c.getInstanceIdIfExists(ownerF, 21, 801, true) == 0L, "cleared stale source cannot be read");

        // Same owner is supported by the original Smali map logic.
        long sameA = c.getInstanceId(ownerE, 30, 1000, true);
        long sameB = c.getInstanceId(ownerE, 31, 1001, true);
        c.swapSlotsAcrossOwnersValidated(ownerE, 30, 1000, ownerE, 31, 1001);
        check(c.getInstanceIdIfExists(ownerE, 30, 1001, true) == sameB, "validated same-owner swap B to A");
        check(c.getInstanceIdIfExists(ownerE, 31, 1000, true) == sameA, "validated same-owner swap A to B");

        c.clearOwner(a); check(c.getRecordAtSlot(a, 5) == null, "clear owner");
        c.resetForNewGame(); check(c.getInstanceId(b, 0, 999, true) == 1, "reset ID sequence");
        System.out.println("ItemManagerStateCoreTest PASS checks=" + checks);
    }
}
