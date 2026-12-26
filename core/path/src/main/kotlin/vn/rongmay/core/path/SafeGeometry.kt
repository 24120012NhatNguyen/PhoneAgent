package vn.rongmay.core.path

import kotlin.math.*

/** A unit-speed line or signed quarter turn in screen coordinates. */
internal class Piece(
    val edge: Int, val start: Double, val length: Double,
    val x: Double, val y: Double, val tx: Double, val ty: Double,
    val radius: Double, val phase: ActionPhase
) {
    val end = start + length
    val endX = if (radius == 0.0) x + tx * length else x + tx * abs(radius) - ty * radius
    val endY = if (radius == 0.0) y + ty * length else y + ty * abs(radius) + tx * radius

    fun write(local: Double, p: MutableRouteSample) {
        if (radius == 0.0) {
            p.x = x + local * tx
            p.y = y + local * ty
            p.tangentX = tx
            p.tangentY = ty
        } else {
            val angle = local / radius
            val c = cos(angle)
            val s = sin(angle)
            p.tangentX = c * tx - s * ty
            p.tangentY = c * ty + s * tx
            p.x = x + radius * (p.tangentY - ty)
            p.y = y + radius * (tx - p.tangentX)
        }
        p.inwardX = -p.tangentY
        p.inwardY = p.tangentX
    }

    fun nearest(px: Double, py: Double): Double {
        val along = (px - x) * tx + (py - y) * ty
        if (radius == 0.0) return along.coerceIn(0.0, length)
        val radial = abs(radius) - sign(radius) * ((py - y) * tx - (px - x) * ty)
        if (along <= 0 || radial <= 0) return if (along > radial) length else 0.0
        return atan2(along, radial) * abs(radius)
    }

    // Both coordinates are monotone throughout each piece, including concave arcs.
    fun overlaps(r: RectDp): Boolean = max(x, endX) > r.left && min(x, endX) < r.right &&
        max(y, endY) > r.top && min(y, endY) < r.bottom
}

public class Loop internal constructor(
    internal val spec: SurfaceSpec, internal val parts: List<Piece>,
    private val limits: RectDp, private val blocked: List<RectDp>
) : RoutePlanContract {
    internal val starts = DoubleArray(5) { e -> parts.firstOrNull { it.edge == e }?.start ?: parts.last().end }
    override val totalLengthDp: Double = starts[4]

    internal fun wrap(distance: Double): Double {
        val d = distance % totalLengthDp
        return if (d < 0) d + totalLengthDp else d
    }

    internal fun index(d: Double): Int {
        var lo = 0
        var hi = parts.lastIndex
        while (lo < hi) {
            val mid = (lo + hi) ushr 1
            if (d < parts[mid].end) hi = mid else lo = mid + 1
        }
        return lo
    }

    private fun fraction(d: Double, edge: Int) =
        ((d - starts[edge]) / (starts[edge + 1] - starts[edge])).coerceIn(0.0, 1.0)

    override fun sampleAt(distanceDp: Double, out: MutableRouteSample): Boolean {
        out.velocityDpPerSecond = 0.0
        out.phaseProgress = 0.0
        out.alpha = 1.0
        out.fadeFromX = 0.0
        out.fadeFromY = 0.0
        out.heightDp = 0.0
        out.shadow = 1.0
        out.wingBeat = 0.0
        if (!distanceDp.isFinite()) {
            out.phase = ActionPhase.HIDDEN
            return false
        }
        val d = wrap(distanceDp)
        val part = parts[index(d)]
        part.write(d - part.start, out)
        // Summing the straight and arc lengths can put an edge one ulp
        // outside its own bounds. A sampled pose must be safe to release.
        out.x = out.x.coerceIn(limits.left, limits.right)
        out.y = out.y.coerceIn(limits.top, limits.bottom)
        out.edge = part.edge
        out.edgeFraction = fraction(d, part.edge)
        out.phase = ActionPhase.BIND
        return true
    }

    override fun locationAt(distanceDp: Double): EdgeLocation {
        require(distanceDp.isFinite()) { "Khoảng cách trên đường chạy không hợp lệ." }
        val d = wrap(distanceDp)
        val edge = parts[index(d)].edge
        return EdgeLocation(edge, fraction(d, edge))
    }

    override fun distanceAt(location: EdgeLocation): Double = with(location) {
        starts[edge] + fraction * (starts[edge + 1] - starts[edge])
    }

    internal fun clear(x: Double, y: Double, endX: Double = x, endY: Double = y): Boolean =
        x >= limits.left && x <= limits.right && y >= limits.top && y <= limits.bottom &&
            blocked.none { max(x, endX) > it.left && min(x, endX) < it.right &&
                max(y, endY) > it.top && min(y, endY) < it.bottom }

    public fun nearest(x: Double, y: Double): Double {
        require(x.isFinite() && y.isFinite() && abs(x) <= 1e8 && abs(y) <= 1e8) { "Điểm thả không hợp lệ." }
        val point = MutableRouteSample()
        var best = Double.POSITIVE_INFINITY
        var result = 0.0
        for (part in parts) {
            val local = part.nearest(x, y)
            part.write(local, point)
            val error = hypot(point.x - x, point.y - y)
            if (error < best) {
                best = error
                result = part.start + local
            }
        }
        return result
    }
}
