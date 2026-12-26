// Ý tưởng insets cấp màn hình của FloatingX 53d22ca (MIT), WindowContext của
// JetOverlay 74e9d9d (Apache-2.0). Ngoại lệ cử chỉ chỉ phủ phần vùng chạm trong dải Back.
package vn.rongmay.app

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.PixelFormat
import android.graphics.Rect
import android.graphics.Region
import android.os.Build
import android.os.SystemClock
import android.view.*
import android.view.WindowManager.LayoutParams
import java.util.Calendar
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

internal class PetWindow(
    context: Context,
    private val store: SpriteStore,
    private val onAttached: () -> Unit,
    private val onFailure: (Exception) -> Unit,
    private val refresh: Runnable
) : View(context), Choreographer.FrameCallback {
    private val wm = context.getSystemService(WindowManager::class.java)
    private val clock = Choreographer.getInstance()
    private val motion = PetMotion(RoundedPath(), 0f, 0f, ViewConfiguration.getLongPressTimeout().toLong())
    private val params = LayoutParams(
        1, 1, LayoutParams.TYPE_APPLICATION_OVERLAY,
        LayoutParams.FLAG_NOT_FOCUSABLE or LayoutParams.FLAG_NOT_TOUCH_MODAL or
            LayoutParams.FLAG_LAYOUT_IN_SCREEN or LayoutParams.FLAG_LAYOUT_NO_LIMITS,
        PixelFormat.TRANSLUCENT
    ).apply {
        title = "RongMayPet"
        // Tọa độ rawX luôn tính từ trái, kể cả khi ngôn ngữ đổi chiều.
        gravity = Gravity.TOP or Gravity.LEFT
        if (Build.VERSION.SDK_INT >= 30) {
            fitInsetsTypes = 0
            layoutInDisplayCutoutMode = LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
        } else if (Build.VERSION.SDK_INT >= 28) {
            layoutInDisplayCutoutMode = LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        }
    }
    private var density = resources.displayMetrics.density
    private var size = 0
    private val area = Rect()
    private val previous = Rect()
    private val touch = Region()
    private val cell = Rect()
    // Tọa độ màn hình: dải Back trái kết thúc ở gestureLeft, dải phải bắt đầu ở gestureRight.
    private var gestureLeft = 0
    private var gestureRight = 0
    private val excluded = Rect()
    private val exclusion = listOf(excluded)
    private var active = false
    private var pointer = -1
    private var imeShown = false

    private var renderer = DragonRenderer(density)
    private val mind = PetMind()
    private val voice = Voice(context)
    private val chirp = Chirp(context)
    private val bubble = LeafBubble(context, wm)
    private val box = Box()
    private val place = Placement()
    private val point = FloatArray(2)
    private val zoneWeights = FloatArray(Rig.PARTS)
    private var art: Art? = null
    private var stance = Stance.CLING
    private var facing = Facing.MIRRORED
    private var perched = true
    // Lệch giữa chỗ đang thấy con vật và tâm đường chạy, để đổi dáng không giật.
    private var grabX = 0f
    private var grabY = 0f
    private var lastFrame = 0L
    private var touchedAt = SystemClock.uptimeMillis()
    private var regionKey = ""
    private var purrLeft = 0

    val light = Light()
    var dark = true
        set(value) {
            if (field == value) return
            field = value
            art = null
            if (active) requestFrame()
        }

    init {
        // Lần đầu ra ngoài: ngồi trên mép dưới, góc trái, quay mặt vào màn. Góc này
        // trên màn chính chỉ lấn chữ G của thanh tìm kiếm, không che nút nào.
        motion.pose.fraction = 1f
        motion.startX = .14f
        isClickable = true
        contentDescription = context.getString(R.string.pet_name)
    }

    fun relight(hour: Float, wall: Int?, accent: Int?) {
        Lighting.at(hour, wall, dark, light, accent)
        if (active) invalidate()
    }

    @Suppress("DEPRECATION")
    private fun readArea() {
        if (Build.VERSION.SDK_INT >= 30) {
            val metrics = wm.currentWindowMetrics
            val insets = metrics.windowInsets
            val bars = insets.getInsetsIgnoringVisibility(
                WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()
            )
            val ime = insets.getInsets(WindowInsets.Type.ime())
            val gestures = insets.getInsetsIgnoringVisibility(WindowInsets.Type.systemGestures())
            gestureLeft = metrics.bounds.left + gestures.left
            gestureRight = metrics.bounds.right - gestures.right
            area.set(metrics.bounds)
            area.left += max(bars.left, ime.left)
            area.right -= max(bars.right, ime.right)
            area.top += max(bars.top, ime.top)
            area.bottom -= max(bars.bottom, ime.bottom)
        } else {
            val display = wm.defaultDisplay
            val real = android.util.DisplayMetrics()
            display.getRealMetrics(real)
            // API 29 chưa đọc được bề rộng dải ở cấp màn hình: đưa cả vùng chạm,
            // hệ thống chỉ áp phần nằm trong dải cử chỉ.
            gestureLeft = real.widthPixels
            gestureRight = real.widthPixels
            val margin = (24 * density).roundToInt()
            area.set(0, margin, real.widthPixels, real.heightPixels - 2 * margin)
            if (isAttachedToWindow) {
                val visible = Rect()
                getWindowVisibleDisplayFrame(visible)
                if (!area.intersect(visible)) area.setEmpty()
                if (Build.VERSION.SDK_INT >= 28) {
                    rootWindowInsets?.displayCutout?.let {
                        area.left = max(area.left, it.safeInsetLeft)
                        area.top = max(area.top, it.safeInsetTop)
                        area.right = minOf(area.right, real.widthPixels - it.safeInsetRight)
                        area.bottom = minOf(area.bottom, real.heightPixels - it.safeInsetBottom)
                    }
                }
            }
        }
    }

    fun fit(): Boolean {
        val oldDensity = density
        density = resources.displayMetrics.density
        // Hộp tính đường chạy. Cửa sổ thật to nhỏ theo dáng, xem Layout.
        size = (52 * density).roundToInt()
        val oldLeft = gestureLeft
        val oldRight = gestureRight
        readArea()
        if (area.width() <= size * 3 || area.height() <= size * 3) return false
        val reduced = !ValueAnimator.areAnimatorsEnabled()
        val changed = area != previous || density != oldDensity || reduced != motion.reduced
        if (density != oldDensity) {
            renderer = DragonRenderer(density)
            store.clear()
            art = null
        }
        if (changed) {
            previous.set(area)
            val config = ViewConfiguration.get(context)
            val now = SystemClock.uptimeMillis()
            if (reduced && motion.moving) motion.pause(now)
            motion.reduced = reduced
            mind.still = reduced
            motion.resize((area.width() - size) / density, (area.height() - size) / density, now,
                config.scaledTouchSlop / density, config.scaledMinimumFlingVelocity / density)
        }
        // Đổi kiểu điều hướng có thể chỉ đổi dải cử chỉ, kể cả khi đang giảm chuyển động.
        if (active && (changed || gestureLeft != oldLeft || gestureRight != oldRight)) {
            regionKey = ""
            requestFrame()
        }
        return true
    }

    private fun centerX() = area.left + size / 2f + density * motion.pose.x
    private fun centerY() = area.top + size / 2f + density * motion.pose.y

    // Bàn phím mở hoặc màn nằm ngang (xem phim, chơi game) thì thu mình lại.
    private fun compact() = imeShown || area.width() > area.height()

    private fun sleepy(now: Long): Boolean {
        val hour = Calendar.getInstance()[Calendar.HOUR_OF_DAY]
        return hour >= 22 || hour < 6 || now - touchedAt > 150_000
    }

    // Chọn dáng, đặt cửa sổ. Trả true nếu cửa sổ cần dời hay đổi cỡ.
    private fun arrange(now: Long): Boolean {
        val pose = motion.pose
        val before = stance
        val next = Layout.stance(pose.phase, pose.edge, compact(), sleepy(now), before)
        val rested = when (pose.phase) {
            Phase.PERCH -> true
            Phase.HELD, Phase.FADE -> perched
            else -> false
        }
        val cx = centerX()
        val cy = centerY()
        val nextFacing = if (pose.phase == Phase.HELD) facing else
            Layout.facing(next, pose.edge, pose.facingRight, cx < area.exactCenterX())
        val switched = next != before || nextFacing != facing || art == null
        val oldX = params.x + params.width / 2f
        val oldY = params.y + params.height / 2f
        if (switched) {
            stance = next
            facing = nextFacing
            val spec = store.spec(Layout.sprite(next, dark))
            val scale = Layout.size(next, dark) * density / spec.tall
            art = store.art(spec.name, scale, 3.2f * density)
            if (next != before && rested && (before == Stance.FLY || before == Stance.WALK)) mind.land()
        }
        perched = rested
        // Đang kéo thì chỗ thấy con vật (tâm đường chạy cộng độ lệch lúc nắm) đi vào phép đặt,
        // để cửa sổ theo đúng quãng ngón đi kể cả khi nó từng bị chặn ở rìa màn.
        val held = pose.phase == Phase.DRAG
        val spec = checkNotNull(art).spec
        val scale = Layout.size(stance, dark) * density / spec.tall
        Layout.place(spec, stance, pose.edge, facing, scale, area.left, area.top, area.right, area.bottom,
            if (held) cx + grabX else cx, if (held) cy + grabY else cy,
            (15 * density).roundToInt(), rested, box, place)
        // Đổi dáng khi đang nghỉ: trượt từ chỗ cũ sang chỗ mới trong chừng một phần năm giây.
        if (switched && !motion.pressed && params.width > 1) {
            grabX = oldX - (box.x + box.width / 2f)
            grabY = oldY - (box.y + box.height / 2f)
            // Đã bám thì chỉ trượt dọc theo mép, không được hở ra khỏi mép.
            if (rested) when (pose.edge) {
                Edge.LEFT, Edge.RIGHT -> grabX = 0f
                Edge.TOP, Edge.BOTTOM -> grabY = 0f
            }
        } else if (!motion.pressed) {
            val keep = kotlin.math.exp(-(now - lastFrame).coerceIn(0L, 100L) / 55f)
            grabX = if (kotlin.math.abs(grabX) < 1f) 0f else grabX * keep
            grabY = if (kotlin.math.abs(grabY) < 1f) 0f else grabY * keep
        }
        val slide = pose.phase != Phase.HELD && !held
        val x = box.x + if (slide) grabX.roundToInt() else 0
        val y = box.y + if (slide) grabY.roundToInt() else 0
        // Đang giữ ngón mà chưa kéo: đứng yên đúng chỗ.
        if (pose.phase == Phase.HELD && !switched) return false
        if (params.x == x && params.y == y && params.width == box.width && params.height == box.height) return false
        params.x = x
        params.y = y
        params.width = box.width
        params.height = box.height
        return true
    }

    // Vùng chạm ôm theo dáng con vật: chỗ trong suốt để app bên dưới nhận.
    private fun updateTouch() {
        val current = art ?: return
        val key = "${current.spec.name}|$facing|${params.width}x${params.height}"
        if (key != regionKey) {
            regionKey = key
            touch.setEmpty()
            val step = max(4, (7 * density).roundToInt())
            var y = 0
            while (y < params.height) {
                var x = 0
                while (x < params.width) {
                    place.inverse(x + step / 2f, y + step / 2f, point)
                    if (current.alphaAt(point[0], point[1]) > 60) {
                        cell.set(x, y, min(x + step, params.width), min(y + step, params.height))
                        touch.op(cell, Region.Op.UNION)
                    }
                    x += step
                }
                y += step
            }
            // Đang bay thì bắt nó phải dễ: cả khoảng giữa hai cánh cũng nhận ngón tay.
            if (stance == Stance.FLY || stance == Stance.WALK) {
                cell.set(params.width / 4, params.height / 5, params.width * 3 / 4, params.height * 4 / 5)
                touch.op(cell, Region.Op.UNION)
            }
            if (Build.VERSION.SDK_INT >= 33) rootSurfaceControl?.setTouchableRegion(touch)
        }
        updateExclusion()
    }

    // Nắm thú kéo vào trong không được thành Back. Chỉ gọi hệ thống khi phần
    // vùng chạm nằm trong dải cử chỉ thay đổi.
    private fun updateExclusion() {
        if (Build.VERSION.SDK_INT < 29) return
        val bounds = touch.bounds
        var left = Layout.gestureStart(params.x, bounds.left, gestureLeft, gestureRight)
        var right = Layout.gestureEnd(params.x, bounds.left, bounds.right, gestureLeft)
        var top = bounds.top
        var bottom = bounds.bottom
        if (left >= right) {
            left = 0
            right = 0
            top = 0
            bottom = 0
        }
        if (left == excluded.left && right == excluded.right && top == excluded.top && bottom == excluded.bottom) return
        excluded.set(left, top, right, bottom)
        systemGestureExclusionRects = if (excluded.isEmpty) emptyList() else exclusion
    }

    fun showPet() {
        if (active) return
        arrange(SystemClock.uptimeMillis())
        active = true
        wm.addView(this, params)
    }

    fun hidePet() {
        clock.removeFrameCallback(this)
        removeCallbacks(refresh)
        removeCallbacks(purr)
        bubble.dismiss()
        chirp.stop()
        if (!active && parent == null) return
        active = false
        pointer = -1
        regionKey = ""
        grabX = 0f
        grabY = 0f
        motion.pause(SystemClock.uptimeMillis())
        if (Build.VERSION.SDK_INT >= 29) {
            excluded.setEmpty()
            systemGestureExclusionRects = emptyList()
        }
        if (parent != null) wm.removeViewImmediate(this)
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        regionKey = ""
        updateTouch()
        onAttached()
        requestFrame()
        // Sẵn các dáng khác để nhấc lên là bay ngay, không khựng.
        for (next in arrayOf(Stance.FLY, Stance.SIT, Stance.CLING)) {
            val name = Layout.sprite(next, dark)
            store.warm(name, Layout.size(next, dark) * density / store.spec(name).tall, 3.2f * density)
        }
    }

    override fun onApplyWindowInsets(insets: WindowInsets): WindowInsets {
        if (Build.VERSION.SDK_INT >= 30) {
            val visible = insets.isVisible(WindowInsets.Type.ime())
            if (visible != imeShown) {
                imeShown = visible
                post(refresh)
            }
        }
        return super.onApplyWindowInsets(insets)
    }

    private fun requestFrame() {
        clock.removeFrameCallback(this)
        if (active) clock.postFrameCallback(this)
    }

    override fun doFrame(frameTimeNanos: Long) {
        if (!active || !isAttachedToWindow) return
        val now = SystemClock.uptimeMillis()
        try {
            motion.tick(now)
            val moved = arrange(now)
            lastFrame = now
            if (moved) wm.updateViewLayout(this, params)
            updateTouch()
            mind.stance = stance
            mind.night = light.night
            val delay = mind.tick(now)
            invalidate()
            when {
                motion.moving || grabX != 0f || grabY != 0f -> clock.postFrameCallback(this)
                delay != null -> if (delay <= 16) clock.postFrameCallback(this)
                    else clock.postFrameCallbackDelayed(this, delay)
            }
        } catch (e: Exception) {
            onFailure(e)
        }
    }

    override fun onDraw(canvas: Canvas) {
        val current = art ?: return
        val ground = perched && (stance == Stance.SIT || stance == Stance.SLEEP || stance == Stance.HANG)
        renderer.draw(canvas, current, mind.posture, place, light,
            SystemClock.uptimeMillis() % 100_000 / 1000f, ground, motion.pose.alpha)
    }

    // Hướng từ mặt con rồng tới ngón tay, -1..1, tính trong không gian của tranh.
    private fun lookAt(x: Float, y: Float) {
        val spec = art?.spec ?: return
        val eye = spec.eyes.firstOrNull() ?: return
        place.inverse(x, y, point)
        val reach = spec.height * .25f
        mind.look((point[0] - eye.x) / reach, (point[1] - eye.y) / reach)
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        val time = event.eventTime
        when (event.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                // Trước API 33 chỉ có thể từ chối ở View. Android vẫn ưu tiên cử chỉ hệ thống.
                if (!touch.contains(event.x.toInt(), event.y.toInt())) return false
                motion.down(event.rawX / density, event.rawY / density, time)
                pointer = event.getPointerId(0)
                touchedAt = SystemClock.uptimeMillis()
                // Chỗ con vật đang hiện so với tâm đường chạy, giữ nguyên khi kéo.
                grabX = params.x + params.width / 2f - centerX()
                grabY = params.y + params.height / 2f - centerY()
                lookAt(event.x, event.y)
            }
            MotionEvent.ACTION_MOVE -> if (event.getPointerId(0) == pointer) {
                motion.move(event.rawX / density, event.rawY / density, time)
                lookAt(event.x, event.y)
            }
            MotionEvent.ACTION_UP -> {
                val gesture = motion.up(event.rawX / density, event.rawY / density, time)
                pointer = -1
                mind.lookAway()
                when (gesture) {
                    Gesture.TAP -> {
                        answer(event.x, event.y)
                        performClick()
                    }
                    Gesture.HOLD -> answer(event.x, event.y, held = true)
                    else -> {}
                }
            }
            MotionEvent.ACTION_CANCEL, MotionEvent.ACTION_POINTER_DOWN -> {
                motion.cancel(time)
                pointer = -1
                mind.lookAway()
            }
            else -> return true
        }
        requestFrame()
        return true
    }

    private val purr = object : Runnable {
        override fun run() {
            if (purrLeft-- <= 0 || !active) return
            performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)
            postDelayed(this, 70)
        }
    }

    // Chạm không mở khung nào. Nó phản ứng đúng chỗ bị chạm rồi nói một dòng trên lá.
    private fun answer(x: Float, y: Float, held: Boolean = false) {
        val current = art ?: return
        place.inverse(x, y, point)
        val zone = if (held) Touch.CHIN else current.rig.zoneAt(point[0], point[1], zoneWeights)
        val now = SystemClock.uptimeMillis()
        mind.react(zone, now)
        chirp.play(zone)
        removeCallbacks(purr)
        performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY)
        if (zone == Touch.CHIN || zone == Touch.HEAD) {
            purrLeft = 9
            postDelayed(purr, 140)
        }
        val hour = Calendar.getInstance()[Calendar.HOUR_OF_DAY]
        // Cuống lá ngậm ngay mép miệng, phiến lá vươn về phía giữa màn.
        val toRight = params.x + params.width / 2 < area.centerX()
        val spec = current.spec
        var mouthX = params.width / 2f
        var mouthY = params.height / 3f
        if (spec.eyes.size == 2) {
            val (a, b) = spec.eyes
            val drop = a.radius * 1.5f
            val mx = (a.x + b.x) / 2 - drop * .35f
            val my = (a.y + b.y) / 2 + drop
            mouthX = place.x(mx, my)
            mouthY = place.y(mx, my)
        }
        val reach = current.spec.eyes.firstOrNull()?.let { it.radius * kotlin.math.abs(place.a + place.b) * 2.6f } ?: 0f
        val stemX = params.x + mouthX + if (toRight) reach else -reach
        bubble.say(voice.line(zone, hour), stemX.roundToInt(), params.y + mouthY.roundToInt(), toRight,
            area.left, area.top, area.right)
    }

    override fun performClick(): Boolean {
        super.performClick()
        return true
    }
}
