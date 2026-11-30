package net.fdgames.mod.weaponfx.runtime;

import android.os.Environment;
import android.util.Log;
import java.io.File;
import java.io.FileWriter;

public final class WeaponEnchantmentFXLog {
    private static final String TAG = "EK_WeaponFX";
    private WeaponEnchantmentFXLog() {}
    public static synchronized void log(String message) {
        Log.d(TAG, message);
        FileWriter writer = null;
        try {
            File download = Environment.getExternalStoragePublicDirectory("Download");
            File directory = new File(download, "Log_ek");
            if (!directory.exists()) directory.mkdirs();
            File file = new File(directory, "WeaponEnchantmentFX_log.txt");
            writer = new FileWriter(file, true);
            writer.write(message);
            writer.write("\n");
            writer.flush();
        } catch (Exception e) {
            Log.e(TAG, "Unable to append WeaponEnchantmentFX log", e);
        } finally {
            if (writer != null) try { writer.close(); } catch (Exception ignored) { }
        }
    }
}
