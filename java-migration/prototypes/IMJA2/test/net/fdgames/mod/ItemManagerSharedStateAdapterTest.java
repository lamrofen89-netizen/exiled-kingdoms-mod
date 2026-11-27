package net.fdgames.mod;
import java.util.HashMap;
public final class ItemManagerSharedStateAdapterTest {
 private static int checks;
 private static void check(boolean c, String m) { checks++; if(!c) throw new AssertionError(m); }
 public static void main(String[] args) {
  Object owner=new Object();
  HashMap<Integer,ItemStatusManager.ItemRecord> map=new HashMap<Integer,ItemStatusManager.ItemRecord>();
  ItemStatusManager.owners.put(owner,map);
  ItemStatusManager.ItemRecord a=new ItemStatusManager.ItemRecord(100,1);
  ItemStatusManager.ItemRecord b=new ItemStatusManager.ItemRecord(200,2);
  a.statuses.put("S", "status-object");
  map.put(1,a); map.put(2,b);
  ItemStatusManager.ItemRecord removed=ItemManagerSharedStateAdapter.clearSlotRecord(owner,2);
  check(removed==b,"clear returns exact removed object"); check(!map.containsKey(2),"clear removes binding");
  map.put(2,b);
  ItemStatusManager.ItemRecord moved=ItemManagerSharedStateAdapter.moveSlotRecord(owner,1,2);
  check(moved==a,"move returns exact source object"); check(map.get(2)==a,"move preserves object reference"); check(!map.containsKey(1),"move removes source");
  check(a.statuses.get("S")=="status-object","move preserves statuses map/object");
  map.clear(); map.put(4,a); map.put(5,b);
  ItemManagerSharedStateAdapter.swapSlotRecords(owner,4,5);
  check(map.get(4)==b && map.get(5)==a,"swap preserves exact refs");
  map.clear(); map.put(7,a);
  ItemManagerSharedStateAdapter.swapSlotRecords(owner,7,8);
  check(!map.containsKey(7) && map.get(8)==a,"occupied to empty swap");
  ItemManagerSharedStateAdapter.swapSlotRecords(owner,8,9);
  check(!map.containsKey(8) && map.get(9)==a,"swap to another empty slot");
  check(ItemManagerSharedStateAdapter.clearSlotRecord(new Object(),0)==null,"missing owner map no-op");
  check(ItemManagerSharedStateAdapter.moveSlotRecord(owner,99,10)==null,"missing source no-op");
  System.out.println("ItemManagerSharedStateAdapterTest PASS checks="+checks);
 }
}
