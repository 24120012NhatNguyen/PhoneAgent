package vn.rongmay.app

import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

// Tư thế tại một khung hình. Góc tính bằng radian, độ dời bằng phần của chiều cao mảnh.
internal class Posture {
    var breath = 0f
    var headTilt = 0f
    var headX = 0f
    var headY = 0f
    var earL = 0f
    var earR = 0f
    var wingL = 0f
    var wingR = 0f
    var tail = 0f
    var squash = 0f
    var lean = 0f
    var lid = 0f       // 0 mở, 1 nhắm
    var happy = false  // nhắm cong lên như đang cười
    var gazeX = 0f     // -1..1
    var gazeY = 0f
    var dilate = 1f
}

// Phép đặt mảnh lên mặt vẽ: x' = a·x + b·y + c, y' = d·x + e·y + f.
internal class Placement {
    var a = 1f
    var b = 0f
    var c = 0f
    var d = 0f
    var e = 1f
    var f = 0f

    fun x(px: Float, py: Float) = a * px + b * py + c
    fun y(px: Float, py: Float) = d * px + e * py + f

    // Điểm trên mặt vẽ trở lại toạ độ mảnh.
    fun inverse(vx: Float, vy: Float, out: FloatArray) {
        val det = a * e - b * d
        out[0] = (e * (vx - c) - b * (vy - f)) / det
        out[1] = (a * (vy - f) - d * (vx - c)) / det
    }

    fun set(other: Placement) {
        a = other.a; b = other.b; c = other.c; d = other.d; e = other.e; f = other.f
    }
}

// Uốn lưới một mảnh tranh tĩnh. Trọng số của từng nút lưới tính sẵn một lần,
// mỗi khung chỉ còn vài phép quay, không cấp phát.
internal class Rig(val spec: SpriteSpec, val cols: Int = 22, val rows: Int = 22) {
    private val count = (cols + 1) * (rows + 1)
    private val weights = FloatArray(count * PARTS)
    private val pivotX = FloatArray(PARTS)
    private val pivotY = FloatArray(PARTS)
    private val centerX = FloatArray(PARTS)
    private val scratch = FloatArray(2)

    init {
        for (joint in spec.joints) {
            val p = joint.part.ordinal
            pivotX[p] = joint.pivotX
            pivotY[p] = joint.pivotY
            centerX[p] = joint.cx
        }
        val w = FloatArray(PARTS)
        for (row in 0..rows) for (col in 0..cols) {
            weightsAt(spec.width * col / cols.toFloat(), spec.height * row / rows.toFloat(), w)
            w.copyInto(weights, (row * (cols + 1) + col) * PARTS)
        }
    }

    fun weightsAt(x: Float, y: Float, out: FloatArray) {
        out.fill(0f)
        for (joint in spec.joints) {
            val dx = (x - joint.cx) / joint.rx
            val dy = (y - joint.cy) / joint.ry
            val d = sqrt(dx * dx + dy * dy)
            val t = ((1.35f - d) / .65f).coerceIn(0f, 1f)
            out[joint.part.ordinal] = maxOf(out[joint.part.ordinal], t * t * (3 - 2 * t))
        }
        val ears = maxOf(out[Part.EAR_L.ordinal], out[Part.EAR_R.ordinal])
        // Tai đi theo đầu. Cánh nằm sau đầu và tai nên không kéo mặt theo.
        out[Part.HEAD.ordinal] = maxOf(out[Part.HEAD.ordinal], ears)
        val face = out[Part.HEAD.ordinal]
        out[Part.WING_L.ordinal] *= 1 - face
        out[Part.WING_R.ordinal] *= 1 - face
    }

    private fun turn(part: Int, angle: Float) {
        if (angle == 0f) return
        val cos = cos(angle)
        val sin = sin(angle)
        val dx = scratch[0] - pivotX[part]
        val dy = scratch[1] - pivotY[part]
        scratch[0] = pivotX[part] + dx * cos - dy * sin
        scratch[1] = pivotY[part] + dx * sin + dy * cos
    }

    // Toạ độ mảnh sau khi uốn, ghi vào out[0], out[1].
    fun bend(p: Posture, x: Float, y: Float, w: FloatArray, offset: Int, out: FloatArray) {
        scratch[0] = x
        scratch[1] = y
        turn(EAR_L, p.earL * w[offset + EAR_L])
        turn(EAR_R, p.earR * w[offset + EAR_R])
        turn(WING_L, p.wingL * w[offset + WING_L])
        turn(WING_R, p.wingR * w[offset + WING_R])
        turn(TAIL, p.tail * w[offset + TAIL])
        val h = spec.height.toFloat()
        val chest = w[offset + CHEST]
        if (chest > 0f) {
            scratch[0] += (scratch[0] - centerX[CHEST]) * .036f * p.breath * chest
            scratch[1] -= h * .008f * p.breath * chest
        }
        val head = w[offset + HEAD]
        if (head > 0f) {
            turn(HEAD, p.headTilt * head)
            scratch[0] += h * p.headX * head
            scratch[1] += h * (p.headY - .012f * p.breath) * head
        }
        // Nén giãn quanh điểm tựa, giữ thể tích. Lắc người như thân mềm.
        val ax = spec.anchorX
        val ay = spec.anchorY
        val sx = ax + (scratch[0] - ax) * (1 + p.squash * .7f)
        val sy = ay + (scratch[1] - ay) * (1 - p.squash)
        out[0] = sx + p.lean * (ay - sy)
        out[1] = sy
    }

    fun mesh(p: Posture, place: Placement, out: FloatArray) {
        var i = 0
        for (row in 0..rows) for (col in 0..cols) {
            bend(p, spec.width * col / cols.toFloat(), spec.height * row / rows.toFloat(),
                weights, (row * (cols + 1) + col) * PARTS, meshPoint)
            out[i++] = place.x(meshPoint[0], meshPoint[1])
            out[i++] = place.y(meshPoint[0], meshPoint[1])
        }
    }

    private val meshPoint = FloatArray(2)

    val vertexFloats get() = count * 2

    // Chạm vào đâu trên con rồng. w là bộ đệm PARTS phần tử.
    fun zoneAt(x: Float, y: Float, w: FloatArray): Touch {
        weightsAt(x, y, w)
        val eyeLine = if (spec.eyes.isEmpty()) {
            spec.joints.firstOrNull { it.part == Part.HEAD }?.cy ?: 0f
        } else spec.eyes.sumOf { it.y.toDouble() }.toFloat() / spec.eyes.size
        return when {
            w[HEAD] > .5f -> if (y < eyeLine + (spec.eyes.firstOrNull()?.radius ?: 0f) * .5f) Touch.HEAD else Touch.CHIN
            w[TAIL] > .3f -> Touch.TAIL
            w[WING_L] > .5f || w[WING_R] > .5f -> Touch.WING
            else -> Touch.BELLY
        }
    }

    companion object {
        val PARTS = Part.entries.size
        private val HEAD = Part.HEAD.ordinal
        private val EAR_L = Part.EAR_L.ordinal
        private val EAR_R = Part.EAR_R.ordinal
        private val WING_L = Part.WING_L.ordinal
        private val WING_R = Part.WING_R.ordinal
        private val TAIL = Part.TAIL.ordinal
        private val CHEST = Part.CHEST.ordinal
    }
}
