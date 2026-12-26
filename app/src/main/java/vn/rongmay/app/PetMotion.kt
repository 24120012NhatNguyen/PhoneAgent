// Theo DragTracker và OverlayPlacement (JetOverlay 74e9d9d, Apache-2.0), đổi sang dp.
// Vết kéo ngắn theo Physics.kt (dsh-pet-android eca369a, MIT), dùng bộ đệm cố định.
package vn.rongmay.app

import kotlin.math.*

internal enum class Gesture { NONE, TAP, HOLD, DRAG }

internal class PetMotion(
    private val path: PetPath,
    private var slop: Float,
    private var threshold: Float,
    private val holdMs: Long
) {
    val pose = Pose()
    val caught = Pose()
    var reduced = false
    // Chỗ đứng lúc mới ra ngoài, theo tỷ lệ bề ngang. 1 là mép phải.
    var startX = 1f
    // Màn đổi cỡ lúc đang giữ: tọa độ ngón cũ hết nghĩa, lấy lại mốc ở mẫu kế tiếp.
    private var rebase = false
    private var width = 0f
    private var height = 0f
    private var downX = 0f
    private var downY = 0f
    private var downTime = 0L
    private val times = LongArray(32)
    private val xs = FloatArray(32)
    private val ys = FloatArray(32)
    private var count = 0
    val pressed get() = pose.phase == Phase.HELD || pose.phase == Phase.DRAG
    val moving get() = !pressed && pose.phase != Phase.PERCH

    fun resize(w: Float, h: Float, time: Long, touchSlop: Float = slop, minSpeed: Float = threshold) {
        slop = touchSlop
        threshold = minSpeed
        if (width == w && height == h) return
        tick(time)
        val x = if (width == 0f) w * startX else pose.x / width * w
        val y = if (height == 0f) h * pose.fraction else pose.y / height * h
        width = w
        height = h
        path.resize(w, h)
        if (pressed) {
            // Ngón còn trên thú thì không thả, chỉ dời theo tỷ lệ.
            pose.x = x
            pose.y = y
            rebase = true
            return
        }
        path.release(x, y, pose.vx, pose.vy, threshold, reduced, time)
        path.sample(time, pose)
    }

    fun tick(time: Long) {
        if (width > 0f && !pressed) path.sample(time, pose)
    }

    fun down(x: Float, y: Float, time: Long) {
        if (pressed) return
        path.sample(time, caught)
        path.sample(time, pose)
        pose.stop(Phase.HELD)
        downX = x
        downY = y
        downTime = time
        count = 0
        rebase = false
        record(x, y, time)
    }

    private fun record(x: Float, y: Float, time: Long) {
        // Một đợt MOVE có thể chứa nhiều mẫu cùng mili giây.
        if (count > 0 && time - times[(count - 1) % times.size] < 4) return
        val i = count++ % times.size
        xs[i] = x
        ys[i] = y
        times[i] = time
    }

    fun move(x: Float, y: Float, time: Long) {
        if (!pressed) return
        if (rebase) {
            rebase = false
            downX = x
            downY = y
            caught.x = pose.x
            caught.y = pose.y
            count = 0
        }
        record(x, y, time)
        val dx = x - downX
        val dy = y - downY
        if (pose.phase == Phase.HELD && dx * dx + dy * dy <= slop * slop) return
        pose.phase = Phase.DRAG
        pose.x = (caught.x + dx).coerceIn(0f, width)
        pose.y = (caught.y + dy).coerceIn(0f, height)
        pose.facingRight = dx > 0
    }

    fun up(x: Float, y: Float, time: Long): Gesture {
        if (!pressed) return Gesture.NONE
        move(x, y, time)
        if (pose.phase == Phase.HELD) {
            cancel(time)
            return if (time - downTime >= holdMs) Gesture.HOLD else Gesture.TAP
        }
        var first = (count - 1) % times.size
        for (back in 2..min(count, times.size)) {
            val i = (count - back) % times.size
            if (time - times[i] > 100) break
            first = i
        }
        val span = time - times[first]
        val scale = if (span >= 8) 1000f / span else 0f
        release((x - xs[first]) * scale, (y - ys[first]) * scale, time)
        return Gesture.DRAG
    }

    fun cancel(time: Long) {
        if (pressed) release(0f, 0f, time)
    }

    fun pause(time: Long) {
        tick(time)
        if (pose.phase == Phase.PERCH) return
        release(0f, 0f, time)
        path.sample(time + 200, pose)
    }

    private fun release(vx: Float, vy: Float, time: Long) {
        path.release(pose.x, pose.y, vx, vy, threshold, reduced, time)
        path.sample(time, pose)
    }
}
