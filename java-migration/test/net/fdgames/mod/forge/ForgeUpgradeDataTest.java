package net.fdgames.mod.forge;

public final class ForgeUpgradeDataTest {
    static final class Fake implements ForgeUpgradeData.ItemManagerAccess {
        boolean equipment=true, skip=false; long id=0, status=0; int idCreates=0, reads=0, writes=0, clears=0;
        public boolean isEquipmentItem(int item){return equipment;}
        public boolean shouldSkipInstanceId(int item){return skip;}
        public long getInstanceIdIfExists(Object o,int s,int i){reads++;return id;}
        public long getInstanceId(Object o,int s,int i){idCreates++;if(id==0)id=99;return id;}
        public long getStatusValue(Object o,int s,int i,String k){return status;}
        public void setStatus(Object o,int s,int i,String k,long v,long exp){writes++;status=v;}
        public void removeStatus(Object o,int s,int i,String k){clears++;status=0;}
    }
    public static void main(String[] args){
        Fake f=new Fake(); Object owner=new Object();
        check(ForgeUpgradeData.getLevel(f,owner,4,501)==0,"missing read returns zero");
        check(f.idCreates==0,"read does not create ID");
        f.id=7; f.status=3;
        check(ForgeUpgradeData.getLevel(f,owner,4,501)==3,"read existing status");
        f.status=9; check(ForgeUpgradeData.getLevel(f,owner,4,501)==6,"clamp above max");
        f.status=-1; check(ForgeUpgradeData.getLevel(f,owner,4,501)==0,"negative status zero");
        f.status=2; check(ForgeUpgradeData.setLevel(f,owner,4,501,4),"write level");
        check(f.writes==1 && f.status==4,"status persisted");
        check(!ForgeUpgradeData.setLevel(f,owner,4,501,7),"reject over cap");
        check(!ForgeUpgradeData.setLevel(f,owner,4,501,-1),"reject negative");
        f.skip=true; check(ForgeUpgradeData.getLevel(f,owner,4,501)==0,"skip-ID item read zero");
        check(!ForgeUpgradeData.setLevel(f,owner,4,501,1),"skip-ID item write rejected");
        f.skip=false; f.equipment=false; check(ForgeUpgradeData.getLevel(f,owner,4,501)==0,"non-equipment read zero");
        check(!ForgeUpgradeData.setLevel(f,owner,4,501,1),"non-equipment write rejected");
        f.equipment=true; ForgeUpgradeData.clearLevel(f,owner,4,501); check(f.clears==1,"clear status");
        f.status=3; check(ForgeUpgradeData.getArmorLevel(f,owner,100,501,0)==0,"zero armor prevents bonus");
        check(ForgeUpgradeData.getArmorLevel(f,owner,100,501,1)==3,"positive armor gets level");
        System.out.println("ForgeUpgradeDataTest: PASS");
    }
    static void check(boolean c,String s){if(!c)throw new AssertionError(s);}
}
