package net.fdgames.mod;
import java.util.HashMap;
import java.util.WeakHashMap;

public final class ItemManagerValidatedSwapCoreTest {
    private static int assertions;
    private static void check(boolean condition, String message) {
        assertions++;
        if (!condition) throw new AssertionError(message);
    }
    private static WeakHashMap<Object, HashMap<Integer, ItemStatusManager.ItemRecord>> owners() {
        return ItemStatusManager.owners;
    }
    private static HashMap<Integer, ItemStatusManager.ItemRecord> map(Object owner) {
        HashMap<Integer, ItemStatusManager.ItemRecord> m=owners().get(owner);
        if(m==null){m=new HashMap<>();owners().put(owner,m);} return m;
    }
    private static ItemStatusManager.ItemRecord rec(int id,long iid){return new ItemStatusManager.ItemRecord(id,iid);}
    private static void reset(){owners().clear();}
    public static void main(String[] args){
        Object a=new Object(), b=new Object();
        reset(); ItemStatusManager.ItemRecord ra=rec(10,1001), rb=rec(20,2002);
        map(a).put(3,ra); map(b).put(7,rb);
        int r=ItemManagerValidatedSwapCore.swapValidated(owners(),a,3,10,b,7,20);
        check(r==(ItemManagerValidatedSwapCore.SOURCE_RECORD_MATCH|ItemManagerValidatedSwapCore.DEST_RECORD_MATCH),"both match flags");
        check(map(a).get(3)==rb && map(b).get(7)==ra,"exact references swapped");

        reset(); ra=rec(99,1003); rb=rec(20,2004); map(a).put(3,ra); map(b).put(7,rb);
        r=ItemManagerValidatedSwapCore.swapValidated(owners(),a,3,10,b,7,20);
        check((r&ItemManagerValidatedSwapCore.SOURCE_RECORD_MISMATCH)!=0,"source mismatch flag");
        check((r&ItemManagerValidatedSwapCore.DEST_RECORD_MATCH)!=0,"destination match flag");
        check(map(a).get(3)==rb && map(b).get(7)==null,"mismatch cleared, valid dest moved back");

        reset(); ra=rec(10,1005); rb=rec(88,2006); map(a).put(3,ra); map(b).put(7,rb);
        r=ItemManagerValidatedSwapCore.swapValidated(owners(),a,3,10,b,7,20);
        check((r&ItemManagerValidatedSwapCore.SOURCE_RECORD_MATCH)!=0,"source match flag");
        check((r&ItemManagerValidatedSwapCore.DEST_RECORD_MISMATCH)!=0,"destination mismatch flag");
        check(map(a).get(3)==null && map(b).get(7)==ra,"source moved, stale destination cleared");

        reset();
        r=ItemManagerValidatedSwapCore.swapValidated(owners(),a,3,10,b,7,20);
        check(r==0,"empty swap returns zero flags");
        check(owners().containsKey(a)&&owners().containsKey(b),"owner maps created");
        check(map(a).isEmpty()&&map(b).isEmpty(),"empty maps stay empty");

        reset(); ra=rec(10,1007); rb=rec(20,2008); map(a).put(3,ra); map(a).put(7,rb);
        r=ItemManagerValidatedSwapCore.swapValidated(owners(),a,3,10,a,7,20);
        check(map(a).get(3)==rb && map(a).get(7)==ra,"same-owner swap");

        reset(); ra=rec(10,1009); map(a).put(3,ra);
        r=ItemManagerValidatedSwapCore.swapValidated(owners(),a,3,10,a,3,10);
        check(map(a).get(3)==ra,"same-slot stable");

        reset();
        r=ItemManagerValidatedSwapCore.swapValidated(owners(),null,3,10,b,7,20);
        check(r==ItemManagerValidatedSwapCore.INVALID_OWNER && owners().isEmpty(),"null owner no mutation");

        System.out.println("PASS "+assertions+" assertions");
    }
}
