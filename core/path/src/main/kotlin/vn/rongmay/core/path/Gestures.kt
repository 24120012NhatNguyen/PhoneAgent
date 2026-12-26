package vn.rongmay.core.path

import kotlin.math.*

/** Separate caller-owned bounds. The touch target is a subset of the safe sprite. */
public class FrameRect {
    public var left: Double = 0.0
        internal set
    public var top: Double = 0.0
        internal set
    public var right: Double = 0.0
        internal set
    public var bottom: Double = 0.0
        internal set
}

public class FrameBounds {
    public val draw: FrameRect = FrameRect()
    public val touch: FrameRect = FrameRect()
}

public fun Loop.bounds(pose: MutableRouteSample, out: FrameBounds) {
    val r = spec.petRadius
    with(out.draw) {
        left = pose.x - r
        top = pose.y - r
        right = pose.x + r
        bottom = pose.y + r
    }
    val shift = min(r * .5, 10.0)
    with(out.touch) {
        left = out.draw.left + max(0.0, shift * pose.inwardX)
        top = out.draw.top + max(0.0, shift * pose.inwardY)
        right = out.draw.right + min(0.0, shift * pose.inwardX)
        bottom = out.draw.bottom + min(0.0, shift * pose.inwardY)
    }
}

public data class Exclusions(public val intervals: List<ClosedFloatingPointRange<Double>>, public val totalDp: Double)

/** Optional per-edge request, after mandatory gesture regions have been removed.
 * Returns the union clipped to the budget, not just a clipped counter. */
public fun Loop.exclusions(edge: Int, requests: List<RectDp>): Exclusions {
    require(edge in 0..3) { "Cạnh không hợp lệ." }
    val horizontal = edge % 2 == 0
    val limit = if (horizontal) spec.width else spec.height
    val intervals = requests.map {
        val a = if (horizontal) it.left else it.top
        val b = if (horizontal) it.right else it.bottom
        require(a.isFinite() && b.isFinite() && a <= b) { "Vùng cử chỉ không hợp lệ." }
        a.coerceIn(0.0, limit)..b.coerceIn(0.0, limit)
    }.sortedBy { it.start }
    val result = ArrayList<ClosedFloatingPointRange<Double>>()
    var total = 0.0
    for (range in intervals) {
        val last = result.lastOrNull()
        val start = max(last?.endInclusive ?: 0.0, range.start)
        val size = min(range.endInclusive - start, 200 - total)
        if (size <= 0) continue
        val from = if (last != null && last.endInclusive == start) result.removeAt(result.lastIndex).start else start
        result.add(from..start + size)
        total += size
    }
    return Exclusions(result, total)
}
