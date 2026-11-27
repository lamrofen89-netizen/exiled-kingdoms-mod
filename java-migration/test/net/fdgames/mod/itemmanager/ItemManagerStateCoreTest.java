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
        c.clearOwner(a); check(c.getRecordAtSlot(a, 5) == null, "clear owner");
        c.resetForNewGame(); check(c.getInstanceId(b, 0, 999, true) == 1, "reset ID sequence");
        System.out.println("ItemManagerStateCoreTest PASS checks=" + checks);
    }
}
