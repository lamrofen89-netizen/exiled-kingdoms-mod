package net.fdgames.mod.forge;
public final class ForgeIntegrationCompileTest {
 public static void main(String[] args) {
  ForgeItemManagerAdapter a=ForgeItemManagerAdapter.INSTANCE; Object owner=new Object();
  a.isEquipmentItem(100); a.shouldSkipInstanceId(100);
  a.getInstanceIdIfExists(owner,100,501); a.getInstanceId(owner,100,501);
  a.getStatusValue(owner,100,501,"FORGE_UPGRADE_LEVEL");
  a.setStatus(owner,100,501,"FORGE_UPGRADE_LEVEL",1L,0L);
  a.removeStatus(owner,100,501,"FORGE_UPGRADE_LEVEL");
  System.out.println("ForgeIntegrationCompileTest: PASS (all adapter API calls compile and link)");
 }
}