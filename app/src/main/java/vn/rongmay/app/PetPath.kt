package vn.rongmay.app

import kotlin.math.*

internal enum class Phase { PERCH, DOCK, RUN, CORNER, FADE, HELD, DRAG }
internal enum class Edge { TOP, RIGHT, BOTTOM, LEFT }

internal class Pose {
    var x = 0f
    var y = 0f
    var vx = 0f
    var vy = 0f
    var edge = Edge.RIGHT
    var fraction = .62f
    var phase = Phase.PERCH
    var progress = 0f
    var alpha = 1f
    var scarfColor = 0
    var facingRight = false

    fun stop(state: Phase) {
        vx = 0f
        vy = 0f
        phase = state
        progress = 0f
        alpha = 1f
    }
}

// Tâm thú tính bằng dp, gốc ở tâm hợp lệ trên trái. Cùng mốc uptime với MotionEvent.
internal interface PetPath {
    fun resize(width: Float, height: Float)
    fun release(x: Float, y: Float, vx: Float, vy: Float, threshold: Float, reduced: Boolean, time: Long)
    fun sample(time: Long, out: Pose)
}

// Đường tạm cho tới khi có T-023. Độ dài tăng theo chiều kim đồng hồ từ đầu cạnh trên.
internal class RoundedPath : PetPath {
    private var w = 0f
    private var h = 0f
    private var r = 0f
    private var arc = 0f
    private var half = 0f
    private var start = 0L
    private var distance = 0f
    private var speed = 0f
    private var runSeconds = RUN_SECONDS
    private var fromX = 0f
    private var fromY = 0f
    private var dockMs = 0
    private var fade = false
    private val target = Pose()

    override fun resize(width: Float, height: Float) {
        require(width.isFinite() && height.isFinite() && width > 0 && height > 0)
        w = width
        h = height
        r = min(36f, min(w, h) / 2)
        arc = r * (PI / 2).toFloat()
        half = w + h - 4 * r + 2 * arc
    }

    private fun nearest(x: Float, y: Float): Float {
        val top = w - 2 * r
        val right = top + arc
        val dx = min(x, w - x)
        val dy = min(y, h - y)
        if (dx < r && dy < r) {
            val a = r * atan2(r - dx, r - dy)
            return if (y < h / 2) {
                if (x < w / 2) 2 * half - a else top + a
            } else {
                if (x < w / 2) half + top + a else half - a
            }
        }
        return when {
            dy <= dx && y <= h / 2 -> x - r
            dy <= dx -> half + w - r - x
            x > w / 2 -> right + y - r
            else -> half + right + h - r - y
        }
    }

    // Chạy qua cung nhưng đậu ở đầu cung gần hơn để hình chạm cạnh thẳng.
    private fun perchAdjustment(at: Float): Float {
        var s = at % half
        if (s < 0) s += half
        val top = w - 2 * r
        val offset = when {
            s >= half - arc -> s - (half - arc)
            s >= top && s <= top + arc -> s - top
            else -> return 0f
        }
        return if (offset < arc / 2) -offset else arc - offset
    }

    override fun release(x: Float, y: Float, vx: Float, vy: Float, threshold: Float, reduced: Boolean, time: Long) {
        start = time
        fromX = x.coerceIn(0f, w)
        fromY = y.coerceIn(0f, h)
        distance = nearest(fromX, fromY)
        point(distance, 1f, target)
        val along = vx * target.vx + vy * target.vy
        speed = if (abs(along) > threshold) sign(along) * abs(along).coerceIn(700f, 1100f) else 0f
        val adjustment = perchAdjustment(distance + speed * RUN_SECONDS / 2)
        if (speed == 0f) {
            distance += adjustment
            point(distance, 0f, target)
        } else {
            // Hãm đều, quãng đường = vận tốc đầu × thời gian / 2. Tránh nhảy ở khung cuối.
            runSeconds = RUN_SECONDS + 2 * adjustment / speed
        }
        val away = hypot(target.x - fromX, target.y - fromY) > .01f
        dockMs = if (away) 140 else 0
        fade = reduced && (away || speed != 0f)
    }

    override fun sample(time: Long, out: Pose) {
        val elapsed = (time - start).coerceAtLeast(0L)
        out.alpha = 1f
        if (fade) {
            val t = min(elapsed / 200f, 1f)
            point(distance + speed * runSeconds / 2, 0f, out)
            if (t < .5f) {
                out.x = fromX
                out.y = fromY
            }
            out.alpha = abs(2 * t - 1)
            if (t < 1f) out.phase = Phase.FADE
            out.progress = t
        } else if (elapsed < dockMs) {
            val t = elapsed.toFloat() / dockMs
            val left = 1 - t
            point(distance, 0f, out)
            out.x += (fromX - target.x) * left * left
            out.y += (fromY - target.y) * left * left
            out.vx = (target.x - fromX) * 2000 * left / dockMs
            out.vy = (target.y - fromY) * 2000 * left / dockMs
            out.phase = Phase.DOCK
            out.progress = t
        } else {
            val t = min((elapsed - dockMs) / (1000 * runSeconds), 1f)
            point(distance + speed * runSeconds * t * (1 - .5f * t), speed * (1 - t), out)
            if (out.phase == Phase.RUN) out.progress = t
        }
        out.facingRight = when {
            abs(out.vx) > .01f -> out.vx > 0
            else -> out.x < w / 2
        }
    }

    // Cạnh dưới và trái là ảnh quay 180° của hai cạnh đầu.
    private fun point(at: Float, velocity: Float, out: Pose) {
        val perimeter = 2 * half
        var s = at % perimeter
        if (s < 0) s += perimeter
        val flipped = s >= half
        if (flipped) s -= half
        val vertical = s >= w - 2 * r + arc
        if (vertical) s -= w - 2 * r + arc
        val length = (if (vertical) h else w) - 2 * r
        val corner = s >= length
        val t = ((s - length) / arc).coerceIn(0f, 1f)
        val angle = t * (PI / 2).toFloat()
        val a = sin(angle)
        val b = cos(angle)
        val forward = if (corner) length + r * a else s
        val inward = r * (1 - b)
        val x = if (vertical) w - inward else r + forward
        val y = if (vertical) r + forward else inward
        val v = if (flipped) -velocity else velocity
        out.x = (if (flipped) w - x else x).coerceIn(0f, w)
        out.y = (if (flipped) h - y else y).coerceIn(0f, h)
        out.vx = if (vertical) -v * a else v * b
        out.vy = if (vertical) v * b else v * a
        if (velocity == 0f) { out.vx = 0f; out.vy = 0f }
        out.edge = when {
            vertical -> if (flipped) Edge.LEFT else Edge.RIGHT
            flipped -> Edge.BOTTOM
            else -> Edge.TOP
        }
        out.fraction = if (vertical) out.y / h else out.x / w
        out.phase = when {
            velocity == 0f -> Phase.PERCH
            corner -> Phase.CORNER
            else -> Phase.RUN
        }
        out.progress = if (velocity < 0) 1 - t else t
    }

    private companion object { const val RUN_SECONDS = 2.4f }
}
