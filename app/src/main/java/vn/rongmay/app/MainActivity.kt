package vn.rongmay.app

import android.Manifest
import android.app.NotificationManager
import android.app.WallpaperManager
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.SharedPreferences
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.GenericShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView

class MainActivity : ComponentActivity() {
    private var notifications by mutableStateOf(false)
    private var allowed by mutableStateOf(false)
    private var pendingStart = false
    private val prefs: SharedPreferences by lazy { getSharedPreferences(Skin.FILE, MODE_PRIVATE) }
    private var dark by mutableStateOf(true)
    private val store by lazy { SpriteStore(assets) }
    private val overlay = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        pendingStart = true
    }
    private val notify = registerForActivityResult(ActivityResultContracts.RequestPermission()) {
        notifications = getSystemService(NotificationManager::class.java).areNotificationsEnabled()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT)
        )
        dark = Skin.isDark(prefs)
        setContent {
            NestScreen(store, CompanionState.status, allowed, notifications, dark, suggestedSkin(), ::choose,
                ::command, ::requestNotifications)
        }
    }

    // Nền máy tối thì con trắng nổi hơn, nền sáng thì con đen. Không biết thì không gợi ý.
    private fun suggestedSkin(): Boolean? {
        if (Build.VERSION.SDK_INT < 27) return null
        val color = getSystemService(WallpaperManager::class.java)
            .getWallpaperColors(WallpaperManager.FLAG_SYSTEM)?.primaryColor?.toArgb() ?: return null
        return Lighting.luminance(color) >= .42f
    }

    private fun choose(value: Boolean) {
        dark = value
        Skin.choose(prefs, value)
    }

    override fun onDestroy() {
        store.close()
        super.onDestroy()
    }

    override fun onPostResume() {
        super.onPostResume()
        notifications = getSystemService(NotificationManager::class.java).areNotificationsEnabled()
        allowed = Settings.canDrawOverlays(this)
        if (pendingStart) {
            pendingStart = false
            if (allowed) command(PetService.START) else CompanionState.status = PetStatus.MISSING
        } else if (CompanionState.status == PetStatus.MISSING && allowed) {
            CompanionState.status = PetStatus.HOME
        }
    }

    private fun requestNotifications() {
        if (Build.VERSION.SDK_INT >= 33 && !shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS)
            && !getPreferences(MODE_PRIVATE).getBoolean("asked_notifications", false)) {
            getPreferences(MODE_PRIVATE).edit().putBoolean("asked_notifications", true).apply()
            notify.launch(Manifest.permission.POST_NOTIFICATIONS)
        } else {
            try {
                startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
            } catch (e: ActivityNotFoundException) {
                Log.w("Nest", "Không tìm thấy cài đặt thông báo", e)
            }
        }
    }

    private fun command(action: String) {
        try {
            val intent = Intent(this, PetService::class.java).setAction(action)
            if (action != PetService.START) {
                startService(intent)
            } else if (!Settings.canDrawOverlays(this)) {
                val request = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION)
                if (Build.VERSION.SDK_INT < 30) request.data = Uri.parse("package:$packageName")
                overlay.launch(request)
            } else {
                CompanionState.status = PetStatus.STARTING
                if (startForegroundService(intent) == null) CompanionState.status = PetStatus.ERROR
            }
        } catch (e: RuntimeException) {
            Log.e("Nest", "Không mở được chế độ đồng hành", e)
            CompanionState.status = PetStatus.ERROR
        }
    }
}

private val Paper = Color(0xFFFFF6E6)
private val Ink = Color(0xFF22332E)
private val Amber = Color(0xFFF2B45A)

@Composable
private fun NestScreen(
    store: SpriteStore, status: PetStatus, allowed: Boolean, notifications: Boolean, dark: Boolean,
    suggested: Boolean?, choose: (Boolean) -> Unit, command: (String) -> Unit, notify: () -> Unit
) {
    var ink by remember { mutableStateOf(Color(0xFFF3EBDD)) }
    var controls by remember { mutableIntStateOf(0) }
    val active = status == PetStatus.OUT || status == PetStatus.HIDDEN
    val message = when (status) {
        PetStatus.HOME -> R.string.pet_intro
        PetStatus.STARTING -> R.string.starting
        PetStatus.OUT -> R.string.outside
        PetStatus.HIDDEN -> R.string.hidden
        PetStatus.MISSING -> R.string.missing
        PetStatus.ERROR -> R.string.error
    }
    Box(Modifier.fillMaxSize()) {
        AndroidView(
            factory = { context ->
                NestView(context, store).also { view ->
                    view.onLight = { ink = Color(view.inkColor or (255 shl 24)) }
                }
            },
            update = { view ->
                view.dark = dark
                view.reserve(controls.toFloat())
            },
            modifier = Modifier.fillMaxSize()
        )
        Column(
            Modifier.align(Alignment.TopStart).statusBarsPadding().padding(start = 26.dp, top = 14.dp, end = 96.dp)
        ) {
            BasicText(stringResource(R.string.nest_title),
                style = TextStyle(color = ink, fontSize = 32.sp, fontFamily = FontFamily.Serif,
                    fontWeight = FontWeight.Bold, fontStyle = FontStyle.Italic, lineHeight = 38.sp))
            Spacer(Modifier.height(4.dp))
            BasicText(stringResource(message),
                style = TextStyle(color = ink.copy(alpha = .86f), fontSize = 15.sp, lineHeight = 21.sp))
        }
        Column(
            Modifier.align(Alignment.BottomCenter).fillMaxWidth()
                .onSizeChanged { controls = it.height }
                .background(Brush.verticalGradient(0f to Color.Transparent, .5f to Color(0x66081210), 1f to Color(0xB3081210)))
                .navigationBarsPadding().padding(start = 24.dp, end = 24.dp, top = 12.dp, bottom = 10.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            if ((!allowed && status == PetStatus.HOME) || status == PetStatus.MISSING) {
                BasicText(stringResource(R.string.settings_hint),
                    style = TextStyle(color = Paper.copy(alpha = .85f), fontSize = 13.sp, textAlign = TextAlign.Center))
                Spacer(Modifier.height(10.dp))
            }
            Row(horizontalArrangement = Arrangement.spacedBy(34.dp), verticalAlignment = Alignment.Bottom) {
                Egg(true, dark, suggested == true, choose)
                Egg(false, !dark, suggested == false, choose)
            }
            Spacer(Modifier.height(8.dp))
            if (status != PetStatus.STARTING) {
                LeafButton(if (active) R.string.stop else R.string.enable_floating_pet) {
                    command(if (active) PetService.STOP else PetService.START)
                }
            }
            if (status == PetStatus.OUT) QuietButton(R.string.hide) { command(PetService.HIDE) }
            if (status == PetStatus.HIDDEN) QuietButton(R.string.show_again) { command(PetService.START) }
            if (active && !notifications) QuietButton(R.string.notifications, notify)
        }
    }
}

// Hai quả trứng trong ổ cành: chạm quả nào thì con đó nở ra. Quả đang chọn có quầng ấm.
@Composable
private fun Egg(dark: Boolean, chosen: Boolean, suggested: Boolean, choose: (Boolean) -> Unit) {
    val assets = LocalContext.current.assets
    val shell = remember(dark) {
        assets.open("nest/egg-" + (if (dark) "black" else "white") + ".webp").use { BitmapFactory.decodeStream(it) }
            .asImageBitmap()
    }
    val label = stringResource(if (dark) R.string.skin_black else R.string.skin_white)
    Column(
        Modifier.selectable(chosen, interactionSource = null, indication = null, role = Role.RadioButton) { choose(dark) }
            .semantics { contentDescription = label },
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Box(Modifier.size(78.dp), contentAlignment = Alignment.BottomCenter) {
            if (chosen) Box(Modifier.fillMaxSize().background(
                Brush.radialGradient(0f to Color(0xCCFFD789), .55f to Color(0x55FFC56B), 1f to Color.Transparent)))
            Image(shell, contentDescription = null, modifier = Modifier.size(if (chosen) 78.dp else 62.dp),
                alpha = if (chosen) 1f else .82f)
        }
        BasicText(
            stringResource(if (suggested) R.string.egg_suggested else if (dark) R.string.egg_black else R.string.egg_white),
            style = TextStyle(color = if (chosen) Amber else Paper.copy(alpha = .75f), fontSize = 12.sp,
                fontFamily = FontFamily.Serif, fontStyle = FontStyle.Italic))
    }
}

// Nút là một chiếc lá, cùng dáng với lá đuôi và lá nó ngậm khi nói.
private val LeafShape = GenericShape { size, _ ->
    val w = size.width
    val h = size.height
    moveTo(0f, h * .55f)
    cubicTo(w * .04f, -h * .08f, w * .5f, -h * .1f, w * .84f, h * .2f)
    quadraticTo(w * .93f, h * .34f, w, h * .36f)
    cubicTo(w * .92f, h * .52f, w * .8f, h * .99f, w * .42f, h * .97f)
    cubicTo(w * .18f, h * .96f, w * .03f, h * .84f, 0f, h * .55f)
    close()
}

@Composable
private fun LeafButton(label: Int, onClick: () -> Unit) {
    Box(
        Modifier.widthIn(max = 330.dp).fillMaxWidth().height(62.dp).clip(LeafShape)
            .background(Brush.linearGradient(listOf(Color(0xFFFFF1C9), Color(0xFFE9D48E), Color(0xFFB9D39A))))
            .drawBehind {
                // Sống lá mảnh chạy dọc.
                val rib = Path().apply {
                    moveTo(size.width * .03f, size.height * .57f)
                    quadraticTo(size.width * .5f, size.height * .86f, size.width * .95f, size.height * .38f)
                }
                drawPath(rib, Color(0x40496B3A), style = Stroke(1.2.dp.toPx()))
            }
            .clickable(role = Role.Button, onClick = onClick),
        contentAlignment = Alignment.Center
    ) {
        BasicText(stringResource(label),
            style = TextStyle(color = Ink, fontSize = 19.sp, fontWeight = FontWeight.Bold, fontFamily = FontFamily.Serif,
                fontStyle = FontStyle.Italic, textAlign = TextAlign.Center))
    }
}

@Composable
private fun QuietButton(label: Int, onClick: () -> Unit) {
    BasicText(
        stringResource(label),
        Modifier.clip(RoundedCornerShape(24.dp)).clickable(role = Role.Button, onClick = onClick)
            .heightIn(min = 48.dp).padding(horizontal = 24.dp, vertical = 14.dp),
        style = TextStyle(color = Paper.copy(alpha = .9f), fontSize = 15.sp, fontWeight = FontWeight.Medium,
            textAlign = TextAlign.Center)
    )
}
