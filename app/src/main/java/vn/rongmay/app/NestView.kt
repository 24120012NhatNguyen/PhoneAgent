package vn.rongmay.app

import android.animation.ValueAnimator
import android.annotation.SuppressLint
import android.app.WallpaperManager
import android.content.Context
import android.graphics.*
import android.os.Build
import android.os.SystemClock
import android.view.Choreographer
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View
import java.util.Calendar
import java.util.Random
import kotlin.math.*

// Tổ: một khung cảnh phủ kín màn. Trời đổi theo giờ thật, con rồng ngồi trên cành
// cỡ lớn, đom đóm ban đêm, cánh hoa ban ngày. Chạm vào nó như ngoài màn hình.
@SuppressLint("ViewConstructor")
internal class NestView(context: Context, private val store: SpriteStore) : View(context), Choreographer.FrameCallback {
    private val density = resources.displayMetrics.density
    private val renderer = DragonRenderer(density)
    private val mind = PetMind()
    private val voice = Voice(context)
    private val chirp = Chirp(context)
    private val leaf = Leaf(density, 17f * resources.displayMetrics.scaledDensity)
    private val light = Light()
    private val place = Placement()
    private val point = FloatArray(2)
    private val zoneWeights = FloatArray(Rig.PARTS)
    private var art: Art? = null

    var dark = true
        set(value) {
            if (field != value) {
                field = value
                art = null
                mind.land()
                relight()
                requestFrame()
            }
        }

    private val sky = Paint()
    private val soft = Paint(Paint.ANTI_ALIAS_FLAG)
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val line = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND }
    private val farHill = Path()
    private val nearHill = Path()
    private val picture = Paint(Paint.FILTER_BITMAP_FLAG or Paint.ANTI_ALIAS_FLAG)
    private val branch = asset("nest/branch.webp")
    private val vine = asset("nest/vine.webp")
    private val cloud = cloudPuff()
    private val farLeaves by lazy { soften(vine) }
    // Trời, mặt trăng, đồi và lá xa vẽ một lần ở nửa độ phân giải: mềm như ảnh chụp.
    private var backdrop: Bitmap? = null
    private val leafShape = Path().apply {
        moveTo(0f, 0f)
        cubicTo(.25f, -.42f, .75f, -.36f, 1f, 0f)
        cubicTo(.72f, .34f, .28f, .40f, 0f, 0f)
        close()
    }
    private val random = Random(20261226)
    private val spot = RectF()
    private val motes = FloatArray(26 * 4) { random.nextFloat() }
    private val stars = FloatArray(70 * 3) { random.nextFloat() }
    private var wall: Int? = null
    private var tint: ColorFilter? = null
    private val grade = ColorMatrix()
    private var ledge = 0f
    private var bottomReserve = 0f
    private var start = SystemClock.uptimeMillis()
    private var touchedAt = start
    private var lineStart = 0L
    private var lineX = 0f
    private var lineY = 0f
    private var running = false
    private var lastLight = 0L

    init {
        contentDescription = context.getString(R.string.pet_name)
        isClickable = true
    }

    private fun relight() {
        if (Build.VERSION.SDK_INT >= 27) {
            wall = context.getSystemService(WallpaperManager::class.java)
                .getWallpaperColors(WallpaperManager.FLAG_SYSTEM)?.primaryColor?.toArgb()
        }
        val now = Calendar.getInstance()
        Lighting.at(now[Calendar.HOUR_OF_DAY] + now[Calendar.MINUTE] / 60f, wall, dark, light)
        // Trong Tổ nền là trời của Tổ chứ không phải hình nền máy.
        val night = light.night > .5f
        light.haloAlpha = if (dark && night) .34f else 0f
        light.rimAlpha = if (night) .9f else .55f
        light.shadow = .34f
        grade.setScale(light.red * (1f - .18f * light.night), light.green * (1f - .12f * light.night), light.blue, 1f)
        tint = ColorMatrixColorFilter(grade)
        if (width > 0 && ledge > 0f) shade()
    }

    val inkColor get() = light.ink
    var onLight: (() -> Unit)? = null

    // Phần đáy dành cho nút của app, cảnh chừa chỗ.
    fun reserve(pixels: Float) {
        if (abs(pixels - bottomReserve) < 1f) return
        bottomReserve = pixels
        layoutScene()
        art = null
        shade()
        invalidate()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        layoutScene()
        relight()
    }

    private fun layoutScene() {
        val w = width.toFloat()
        val h = height.toFloat()
        if (w == 0f) return
        val floor = h - if (bottomReserve > 0f) bottomReserve else h * .25f
        ledge = floor - 30f * density
        farHill.rewind()
        farHill.moveTo(0f, ledge - h * .08f)
        farHill.cubicTo(w * .22f, ledge - h * .19f, w * .38f, ledge - h * .03f, w * .6f, ledge - h * .09f)
        farHill.cubicTo(w * .78f, ledge - h * .145f, w * .9f, ledge - h * .17f, w, ledge - h * .12f)
        farHill.lineTo(w, h)
        farHill.lineTo(0f, h)
        farHill.close()
        nearHill.rewind()
        nearHill.moveTo(0f, ledge + h * .02f)
        nearHill.cubicTo(w * .2f, ledge - h * .05f, w * .45f, ledge + h * .055f, w * .72f, ledge - h * .005f)
        nearHill.cubicTo(w * .86f, ledge - h * .035f, w * .95f, ledge - h * .02f, w, ledge - h * .03f)
        nearHill.lineTo(w, h)
        nearHill.lineTo(0f, h)
        nearHill.close()
    }

    private fun asset(name: String): Bitmap =
        context.assets.open(name).use { BitmapFactory.decodeStream(it) }.apply { setHasMipMap(true) }

    // Một cụm mây mềm, dùng lại nhiều lần với cỡ và độ mờ khác nhau.
    private fun cloudPuff(): Bitmap {
        val bitmap = Bitmap.createBitmap(320, 170, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        val brush = Paint(Paint.ANTI_ALIAS_FLAG)
        for ((x, y, r) in listOf(Triple(80f, 76f, 44f), Triple(130f, 58f, 56f), Triple(188f, 66f, 50f),
                Triple(238f, 80f, 38f), Triple(160f, 82f, 60f), Triple(46f, 90f, 28f), Triple(280f, 90f, 26f))) {
            brush.shader = RadialGradient(x, y, r, intArrayOf(0xB0FFFFFF.toInt(), 0x50FFFFFF, 0x00FFFFFF),
                floatArrayOf(0f, .65f, 1f), Shader.TileMode.CLAMP)
            canvas.drawCircle(x, y, r, brush)
        }
        return bitmap
    }

    // Làm mờ kiểu ống kính: thu từng nửa cho mượt, rồi trung bình hộp ba lượt.
    private fun soften(source: Bitmap): Bitmap {
        var small = source
        repeat(2) { small = Bitmap.createScaledBitmap(small, small.width / 2, small.height / 2, true) }
        val w = small.width + 16
        val h = small.height + 16
        val pixels = IntArray(w * h)
        small.getPixels(pixels, 8 * w + 8, w, 0, 0, small.width, small.height)
        val alpha = IntArray(w * h) { pixels[it] ushr 24 }
        val other = IntArray(w * h)
        fun pass(from: IntArray, to: IntArray, length: Int, lines: Int, step: Int, stride: Int) {
            for (line in 0 until lines) {
                var sum = 0
                for (i in 0 until length) {
                    if (i == 0) for (k in 0..4) sum += from[line * stride + k * step]
                    to[line * stride + i * step] = sum / 9
                    if (i + 5 < length) sum += from[line * stride + (i + 5) * step]
                    if (i - 4 >= 0) sum -= from[line * stride + (i - 4) * step]
                }
            }
        }
        repeat(3) {
            pass(alpha, other, w, h, 1, w)
            pass(other, alpha, h, w, w, 1)
        }
        for (i in pixels.indices) pixels[i] = (alpha[i] shl 24) or 0xFFFFFF
        return Bitmap.createBitmap(pixels, w, h, Bitmap.Config.ARGB_8888)
    }

    private fun glowDisc(canvas: Canvas, x: Float, y: Float, radius: Float, color: Int, alpha: Int) {
        soft.shader = RadialGradient(x, y, radius, (alpha shl 24) or color, color and 0xFFFFFF, Shader.TileMode.CLAMP)
        canvas.drawCircle(x, y, radius, soft)
        soft.shader = null
    }

    private fun shade() {
        val w = width
        val h = height
        if (w == 0 || h == 0 || bottomReserve == 0f) return
        val bitmap = Bitmap.createBitmap(w / 2, h / 2, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        canvas.scale(.5f, .5f)
        paintBackdrop(canvas, w.toFloat(), h.toFloat())
        backdrop = bitmap
        onLight?.invoke()
    }

    private fun paintBackdrop(canvas: Canvas, w: Float, h: Float) {
        val top = light.skyTop or (255 shl 24)
        val bottom = light.skyBottom or (255 shl 24)
        sky.shader = LinearGradient(0f, 0f, 0f, h * .78f,
            intArrayOf(top, Lighting.mix(light.skyTop, light.skyBottom, .5f) or (255 shl 24), bottom),
            floatArrayOf(0f, .52f, 1f), Shader.TileMode.CLAMP)
        canvas.drawRect(0f, 0f, w, h, sky)
        val night = light.night > .5f
        // Mặt trăng hoặc mặt trời lớn, lệch phải sau đầu nó, quầng tan dần.
        // Trăng ở trên trái, cùng phía nguồn sáng đã đổ lên rồng và cành.
        val cx = w * .22f
        val cy = h * .31f
        val r = w * .19f
        val disc = if (night) 0xF4E8C4 else 0xFFF3D2
        glowDisc(canvas, cx, cy, r * 2.9f, disc, if (night) 0x3C else 0x70)
        soft.shader = RadialGradient(cx - r * .3f, cy - r * .3f, r * 1.5f,
            intArrayOf((0xFF shl 24) or if (night) 0xFFF8E2 else 0xFFFCF0, (0xFF shl 24) or disc,
                (0xFF shl 24) or if (night) 0xD9CCA4 else 0xFFE3AE), floatArrayOf(0f, .6f, 1f), Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, r, soft)
        soft.shader = null
        if (night) {
            glowDisc(canvas, cx - r * .3f, cy - r * .12f, r * .34f, 0xB9AA85, 0x66)
            glowDisc(canvas, cx + r * .34f, cy + r * .3f, r * .24f, 0xB9AA85, 0x5C)
            glowDisc(canvas, cx + r * .14f, cy - r * .46f, r * .15f, 0xB9AA85, 0x55)
        }
        // Đồi xa mờ dần vào chân trời.
        fill.shader = LinearGradient(0f, ledge - h * .2f, 0f, ledge + h * .04f,
            light.far or (255 shl 24), Lighting.mix(light.far, light.skyBottom, .55f) or (255 shl 24), Shader.TileMode.CLAMP)
        canvas.drawPath(farHill, fill)
        fill.shader = LinearGradient(0f, ledge - h * .06f, 0f, h,
            light.near or (255 shl 24), Lighting.mix(light.near, 0x000000, .45f) or (255 shl 24), Shader.TileMode.CLAMP)
        canvas.drawPath(nearHill, fill)
        fill.shader = null
        // Tán lá xa ngoài tiêu cự: thu thật nhỏ rồi phóng lên là mờ.
        val blurred = farLeaves
        picture.colorFilter = PorterDuffColorFilter(
            (0xFF shl 24) or Lighting.mix(light.far, light.near, .6f), PorterDuff.Mode.SRC_IN)
        picture.alpha = 150
        val drop = vine.height / vine.width.toFloat()
        spot.set(-w * .2f, ledge - h * .36f, w * .34f, ledge - h * .36f + w * .54f * drop)
        canvas.drawBitmap(blurred, null, spot, picture)
        canvas.save()
        canvas.scale(-1f, 1f, w / 2, 0f)
        spot.set(-w * .26f, ledge - h * .2f, w * .24f, ledge - h * .2f + w * .5f * drop)
        canvas.drawBitmap(blurred, null, spot, picture)
        canvas.restore()
        picture.colorFilter = null
        picture.alpha = 255
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        setRunning(true)
    }

    override fun onDetachedFromWindow() {
        chirp.stop()
        setRunning(false)
        super.onDetachedFromWindow()
    }

    override fun onWindowVisibilityChanged(visibility: Int) {
        super.onWindowVisibilityChanged(visibility)
        setRunning(visibility == VISIBLE)
        if (visibility == VISIBLE) {
            relight()
            invalidate()
        }
    }

    private fun setRunning(value: Boolean) {
        running = value
        Choreographer.getInstance().removeFrameCallback(this)
        if (value) Choreographer.getInstance().postFrameCallback(this)
    }

    private fun requestFrame() {
        if (running) setRunning(true)
    }

    override fun doFrame(frameTimeNanos: Long) {
        if (!running) return
        val now = SystemClock.uptimeMillis()
        if (now - lastLight > 60_000) {
            lastLight = now
            relight()
        }
        mind.still = !ValueAnimator.areAnimatorsEnabled()
        mind.night = light.night
        mind.stance = stance(now)
        val delay = mind.tick(now)
        invalidate()
        // Cảnh có đom đóm trôi nên vẽ tối thiểu 30 khung; giảm chuyển động thì đứng yên.
        val wait = if (mind.still) delay else if (delay != null && delay <= 16) 0L else 33L
        if (wait != null) {
            if (wait == 0L) Choreographer.getInstance().postFrameCallback(this)
            else Choreographer.getInstance().postFrameCallbackDelayed(this, wait)
        }
    }

    private fun stance(now: Long): Stance {
        val hour = Calendar.getInstance()[Calendar.HOUR_OF_DAY]
        return if ((hour >= 23 || hour < 6) && now - touchedAt > 25_000 && now - start > 25_000) Stance.SLEEP else Stance.SIT
    }

    private var loading = ""

    // Mảnh rồng nạp ở luồng nền: Tổ hiện ngay, con rồng đáp xuống khi sẵn sàng.
    private fun seat(): Art? {
        val wanted = Layout.sprite(mind.stance, dark)
        val current = art
        if (current != null && current.spec.name == wanted) return current
        val spec = store.spec(wanted)
        val w = width.toFloat()
        // Cỡ lớn nhất còn vừa bề ngang và chừa trời phía trên cho tựa đề.
        val room = ledge - height * .2f
        val scale = if (mind.stance == Stance.SLEEP) w * .72f / spec.width
        else min(w * .94f / spec.width, room / spec.tall)
        val loaded = store.ready(wanted, scale)
        if (loaded != null) {
            if (current == null || current.spec.name != wanted) mind.land()
            art = loaded
            place.a = scale
            place.e = scale
            return loaded
        }
        if (loading != "$wanted$scale") {
            loading = "$wanted$scale"
            store.warm(wanted, scale, 3f * density) { postInvalidate() }
        }
        return current
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat()
        val h = height.toFloat()
        val now = SystemClock.uptimeMillis()
        val seconds = (now - start) / 1000f
        val still = mind.still
        val time = if (still) 0f else seconds
        backdrop?.let {
            spot.set(0f, 0f, w, h)
            canvas.drawBitmap(it, null, spot, picture)
        }
        heavens(canvas, w, h, time)
        perch(canvas, w, time)

        val current = seat()
        if (current != null) {
            val spec = current.spec
            val scale = place.a
            place.c = w * .5f - spec.width * scale * .5f
            place.f = ledge + 7f * density - spec.anchorY * scale
            renderer.draw(canvas, current, mind.posture, place, light, seconds, ground = true)
        }
        hanging(canvas, w, time)
        motes(canvas, w, h, time)
        if (lineStart != 0L) {
            val age = (now - lineStart) / 1000f
            if (age > 3.2f) lineStart = 0L else {
                val grow = if (still) 1f else 1f - exp(-age * 11f) * cos(age * 13f)
                leaf.draw(canvas, lineX, lineY, grow, ((3.2f - age) / .4f).coerceIn(0f, 1f))
            }
        }
    }

    // Sao nhấp nháy và mây trôi là phần động duy nhất của trời.
    private fun heavens(canvas: Canvas, w: Float, h: Float, time: Float) {
        val night = light.night
        if (night > .2f) {
            for (i in 0 until stars.size / 3) {
                val twinkle = .6f + .4f * sin(time * (.4f + stars[i * 3 + 2]) * 2 + i)
                fill.color = 0xFFF6EFD8.toInt()
                fill.alpha = (night * twinkle * (60 + 150 * stars[i * 3 + 2])).toInt().coerceIn(0, 255)
                canvas.drawCircle(stars[i * 3] * w, stars[i * 3 + 1] * h * .5f,
                    density * (.5f + 1.1f * stars[i * 3 + 2] * stars[i * 3 + 2]), fill)
            }
        }
        picture.alpha = if (night > .5f) 60 else 170
        for (i in 0..2) {
            val span = w * 1.9f
            val x = ((i * w * .67f + time * (4f + i * 1.6f) * density) % span) - w * .7f
            // Dải đầu lướt ngang mặt trăng.
            val y = h * (.29f + .1f * i) - if (i == 2) h * .34f else 0f
            val u = w * (.62f - .1f * i)
            spot.set(x, y, x + u, y + u * .53f)
            canvas.drawBitmap(cloud, null, spot, picture)
        }
        picture.alpha = 255
    }

    // Cành rêu dựng bằng Blender. Cột 44% của mặt cành nằm ở 268/560 chiều cao ảnh.
    private fun perch(canvas: Canvas, w: Float, time: Float) {
        val width = w * 1.14f
        val height = width * branch.height / branch.width
        val top = ledge - height * .485f
        spot.set(-w * .1f, top, -w * .1f + width, top + height)
        picture.colorFilter = tint
        canvas.drawBitmap(branch, null, spot, picture)
        picture.colorFilter = null
        if (light.glow > .1f) {
            val pulse = .8f + .2f * sin(time * 1.3f)
            glowDisc(canvas, spot.left + width * .796f, top + height * .38f, width * .09f, 0xFFB870,
                (light.glow * pulse * 110).toInt())
        }
    }

    // Chùm lá rủ góc trên bên phải, đung đưa rất chậm quanh cuống.
    private fun hanging(canvas: Canvas, w: Float, time: Float) {
        val width = w * .42f
        val height = width * vine.height / vine.width
        canvas.save()
        canvas.translate(w, 0f)
        canvas.rotate(sin(time * .55f) * 1.6f)
        canvas.scale(-1f, 1f)
        spot.set(-w * .07f, -height * .1f, -w * .07f + width, height * .9f)
        picture.colorFilter = tint
        canvas.drawBitmap(vine, null, spot, picture)
        picture.colorFilter = null
        canvas.restore()
    }

    private fun petal(canvas: Canvas, x: Float, y: Float, length: Float, angle: Float, color: Int, alpha: Int) {
        canvas.save()
        canvas.translate(x, y)
        canvas.rotate(angle)
        canvas.scale(length, length)
        fill.color = color or (255 shl 24)
        fill.alpha = alpha
        canvas.drawPath(leafShape, fill)
        canvas.restore()
    }

    // Đêm là đom đóm, ngày là cánh mai bay.
    private fun motes(canvas: Canvas, w: Float, h: Float, time: Float) {
        val night = light.night > .5f
        val count = if (night) 18 else 9
        for (i in 0 until count) {
            val a = motes[i * 4]
            val b = motes[i * 4 + 1]
            val c = motes[i * 4 + 2]
            val d = motes[i * 4 + 3]
            if (night) {
                val x = a * w + sin(time * (.25f + c * .3f) + d * 7) * 22f * density
                val y = h * .24f + b * (ledge - h * .2f) + cos(time * (.2f + d * .3f) + c * 7) * 18f * density
                val pulse = max(0f, sin(time * (.7f + c) + d * 9))
                soft.color = 0xFFDDF08A.toInt()
                soft.alpha = (pulse * 45).toInt()
                canvas.drawCircle(x, y, 9f * density, soft)
                soft.alpha = (60 + pulse * 180).toInt()
                canvas.drawCircle(x, y, (1.1f + c) * density, soft)
            } else {
                val fall = (b + time * (.012f + c * .012f)) % 1f
                val x = a * w + sin(time * .5f + d * 9) * 26f * density
                val y = fall * (ledge + 40f * density)
                petal(canvas, x, y, (7f + 6f * c) * density, time * 30f * (d - .5f) + d * 360f,
                    if (d > .35f) 0xFFD978 else 0xFFF0C2, 215)
            }
        }
    }

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        val current = art ?: return false
        val spec = current.spec
        place.inverse(event.x, event.y, point)
        val eye = spec.eyes.firstOrNull()
        when (event.actionMasked) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_MOVE -> {
                if (eye != null) mind.look((point[0] - eye.x) / (spec.height * .25f), (point[1] - eye.y) / (spec.height * .25f))
                requestFrame()
            }
            MotionEvent.ACTION_UP -> {
                mind.lookAway()
                if (current.alphaAt(point[0], point[1]) > 40) {
                    answer(current, current.rig.zoneAt(point[0], point[1], zoneWeights))
                    performClick()
                }
                requestFrame()
            }
            MotionEvent.ACTION_CANCEL -> mind.lookAway()
        }
        return true
    }

    private fun answer(current: Art, zone: Touch) {
        val now = SystemClock.uptimeMillis()
        touchedAt = now
        mind.react(zone, now)
        chirp.play(zone)
        performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY)
        leaf.set(voice.line(zone, Calendar.getInstance()[Calendar.HOUR_OF_DAY]), true)
        // Lá mọc ngay bên má nó, như đang ngậm.
        val eyes = current.spec.eyes
        val cheekX = if (eyes.size == 2) place.x(eyes[1].x + eyes[1].radius * 1.6f, eyes[1].y) else width * .6f
        val cheekY = if (eyes.size == 2) place.y(eyes[1].x, eyes[1].y + eyes[1].radius * 2f) else height * .4f
        lineX = cheekX.coerceAtMost(width - leaf.width - 8f * density)
        lineY = cheekY - leaf.height / 2
        lineStart = now
        announceForAccessibility(context.getString(R.string.pet_name))
    }

    override fun performClick(): Boolean {
        super.performClick()
        return true
    }
}
