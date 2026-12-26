// Vòng đời theo JetOverlay 74e9d9d (Apache-2.0), xử lý lỗi WindowManager
// theo FloatingX 53d22ca (MIT). Chỉ thao tác từ Tổ được tạo phiên.
package vn.rongmay.app

import android.app.*
import android.app.WallpaperColors
import android.app.WallpaperManager
import android.content.*
import android.content.pm.ServiceInfo
import android.content.res.Configuration
import android.hardware.display.DisplayManager
import android.os.*
import android.provider.Settings
import android.util.Log
import android.view.Display
import android.view.WindowManager
import androidx.compose.runtime.*
import java.util.Calendar

internal enum class PetStatus { HOME, STARTING, OUT, HIDDEN, MISSING, ERROR }

internal object CompanionState {
    var status by mutableStateOf(PetStatus.HOME)
}

class PetService : Service() {
    private val session = PetSession()
    private val main = Handler(Looper.getMainLooper())
    private val refresh = Runnable { if (session.running) reconcile() }
    private var window: PetWindow? = null
    private var store: SpriteStore? = null
    private var registered = false
    private var wall: Int? = null
    private var accent: Int? = null
    private var wallListener: Any? = null
    private val prefs by lazy { getSharedPreferences(Skin.FILE, MODE_PRIVATE) }
    private val skin = SharedPreferences.OnSharedPreferenceChangeListener { _, _ -> main.post(refresh) }
    private val permission = AppOpsManager.OnOpChangedListener { _, pkg ->
        if (pkg == packageName || pkg == null) main.post(refresh)
    }
    private val screen = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (!session.running) return
            when (intent.action) {
                Intent.ACTION_SCREEN_OFF, Intent.ACTION_SCREEN_ON, Intent.ACTION_USER_PRESENT ->
                    reconcile(intent.action)
            }
        }
    }

    override fun onBind(intent: Intent?) = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        try {
            when (intent?.action) {
                START -> {
                    session.start()
                    foreground()
                    if (window == null) initialize()
                    reconcile()
                }
                HIDE -> if (session.running) {
                    session.hide(SystemClock.elapsedRealtime())
                    reconcile()
                } else finishSession(PetStatus.HOME)
                else -> finishSession(PetStatus.HOME)
            }
        } catch (e: RuntimeException) {
            failed(e)
        } catch (e: java.io.IOException) {
            failed(e)
        }
        return START_NOT_STICKY
    }

    private fun initialize() {
        val context = if (Build.VERSION.SDK_INT >= 30) {
            val display = getSystemService(DisplayManager::class.java).getDisplay(Display.DEFAULT_DISPLAY)
            createDisplayContext(display).createWindowContext(WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY, null)
        } else this
        val sprites = SpriteStore(assets)
        store = sprites
        window = PetWindow(context, sprites, {
            if (session.running) CompanionState.status = PetStatus.OUT
        }, ::failed, refresh)
        val filter = IntentFilter(Intent.ACTION_SCREEN_OFF).apply {
            addAction(Intent.ACTION_SCREEN_ON)
            addAction(Intent.ACTION_USER_PRESENT)
        }
        // Chỉ ba broadcast được hệ thống bảo vệ. Nhận cả khi System UI dùng UID riêng.
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(screen, filter, RECEIVER_EXPORTED)
        else registerReceiver(screen, filter)
        registered = true
        getSystemService(AppOpsManager::class.java).startWatchingMode(
            AppOpsManager.OPSTR_SYSTEM_ALERT_WINDOW, packageName, permission
        )
        prefs.registerOnSharedPreferenceChangeListener(skin)
        if (Build.VERSION.SDK_INT >= 27) watchWallpaper()
    }

    // Màu chủ đạo của hình nền làm ánh viền. Không cần quyền, không đọc ảnh.
    @android.annotation.TargetApi(27)
    private fun watchWallpaper() {
        val manager = getSystemService(WallpaperManager::class.java)
        read(manager.getWallpaperColors(WallpaperManager.FLAG_SYSTEM))
        val listener = WallpaperManager.OnColorsChangedListener { colors: WallpaperColors?, which ->
            if (which and WallpaperManager.FLAG_SYSTEM != 0) {
                read(colors)
                if (session.running) main.post(refresh)
            }
        }
        manager.addOnColorsChangedListener(listener, main)
        wallListener = listener
    }

    @android.annotation.TargetApi(27)
    private fun read(colors: WallpaperColors?) {
        wall = colors?.primaryColor?.toArgb()
        accent = colors?.let {
            Lighting.accent(listOfNotNull(it.primaryColor, it.secondaryColor, it.tertiaryColor)
                .map { color -> color.toArgb() }.toIntArray())
        }
    }

    private fun hourNow(): Float = Calendar.getInstance().let { it[Calendar.HOUR_OF_DAY] + it[Calendar.MINUTE] / 60f }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        if (session.running) main.post(refresh)
    }

    private fun reconcile(action: String? = null) {
        main.removeCallbacks(refresh)
        try {
            val pet = checkNotNull(window)
            pet.dark = Skin.isDark(prefs)
            pet.relight(hourNow(), wall, accent)
            val now = SystemClock.elapsedRealtime()
            val interactive = action != Intent.ACTION_SCREEN_OFF &&
                getSystemService(PowerManager::class.java).isInteractive
            val awake = interactive && !getSystemService(KeyguardManager::class.java).isKeyguardLocked
            val space = awake && now >= session.hiddenUntil && pet.fit()
            val granted = Settings.canDrawOverlays(this)
            if (session.shouldShow(now, awake, space, granted)) {
                pet.showPet()
                if (pet.isAttachedToWindow) CompanionState.status = PetStatus.OUT
            } else if (!session.running) {
                finishSession(PetStatus.MISSING)
                return
            } else {
                pet.hidePet()
                CompanionState.status = PetStatus.HIDDEN
            }
            // Không đánh thức máy. AppOps báo mất quyền cả trong lúc ẩn.
            val delay = session.nextCheck(now, interactive, awake,
                action == Intent.ACTION_USER_PRESENT, action == Intent.ACTION_SCREEN_ON)
            if (delay != null) main.postDelayed(refresh, delay)
            if (action != null || !awake) {
                Log.d("PetService", "event=$action interactive=$interactive unlocked=$awake " +
                    "space=$space attached=${pet.isAttachedToWindow} checkMs=$delay")
            }
        } catch (e: RuntimeException) {
            failed(e)
        }
    }

    private fun failed(error: Exception) {
        Log.e("PetService", "Không thể giữ cửa sổ nổi", error)
        finishSession(if (Settings.canDrawOverlays(this)) PetStatus.ERROR else PetStatus.MISSING)
    }

    private fun detach() {
        session.stop()
        main.removeCallbacks(refresh)
        try {
            window?.hidePet()
        } catch (e: RuntimeException) {
            Log.w("PetService", "Không tháo được cửa sổ", e)
        }
    }

    private fun finishSession(status: PetStatus) {
        detach()
        CompanionState.status = status
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    override fun onDestroy() {
        if (session.running) CompanionState.status = PetStatus.HOME
        detach()
        if (registered) {
            unregisterReceiver(screen)
            getSystemService(AppOpsManager::class.java).stopWatchingMode(permission)
        }
        prefs.unregisterOnSharedPreferenceChangeListener(skin)
        if (Build.VERSION.SDK_INT >= 27) unwatchWallpaper()
        store?.close()
        super.onDestroy()
    }

    @android.annotation.TargetApi(27)
    private fun unwatchWallpaper() {
        val listener = wallListener as? WallpaperManager.OnColorsChangedListener ?: return
        getSystemService(WallpaperManager::class.java).removeOnColorsChangedListener(listener)
    }

    private fun foreground() {
        val channel = "floating_pet"
        getSystemService(NotificationManager::class.java).createNotificationChannel(
            NotificationChannel(channel, getString(R.string.nest_title), NotificationManager.IMPORTANCE_LOW)
        )
        val open = PendingIntent.getActivity(this, 0,
            Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE)
        val note = Notification.Builder(this, channel)
            .setContentTitle(getString(R.string.companion))
            .setContentText(getString(R.string.return_home))
            .setContentIntent(open)
            .setSmallIcon(R.drawable.ic_cloud)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .addAction(action(HIDE, R.string.hide))
            .addAction(action(STOP, R.string.stop))
            .build()
        if (Build.VERSION.SDK_INT >= 34) startForeground(30, note, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        else startForeground(30, note)
    }

    private fun action(command: String, label: Int): Notification.Action {
        val intent = Intent(this, PetService::class.java).setAction(command)
        val pending = PendingIntent.getService(this, 0, intent, PendingIntent.FLAG_IMMUTABLE)
        return Notification.Action.Builder(null, getString(label), pending).build()
    }

    internal companion object {
        const val START = "vn.rongmay.app.START"
        const val HIDE = "vn.rongmay.app.HIDE"
        const val STOP = "vn.rongmay.app.STOP"
    }
}
