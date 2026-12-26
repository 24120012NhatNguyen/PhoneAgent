package vn.rongmay.app

import android.content.SharedPreferences

// Bộ da đã chọn, dùng chung giữa Tổ và thú ngoài màn hình.
internal object Skin {
    const val FILE = "pet"
    private const val KEY = "dark"

    fun isDark(prefs: SharedPreferences) = prefs.getBoolean(KEY, true)

    fun choose(prefs: SharedPreferences, dark: Boolean) = prefs.edit().putBoolean(KEY, dark).apply()
}
