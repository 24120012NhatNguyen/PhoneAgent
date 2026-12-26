package vn.rongmay.core.path

import java.util.PriorityQueue
import kotlin.math.*

private const val GAP = 0.01
private val dx = doubleArrayOf(1.0, 0.0, -1.0, 0.0)
private val dy = doubleArrayOf(0.0, 1.0, 0.0, -1.0)
private val RectDp.width get() = right - left
private val RectDp.height get() = bottom - top
private val RectDp.usable get() = width >= 2 && height >= 2

public object RouteBuilder {
    public fun build(surface: ValidatedSurface): RouteBuildContract {
        val s = surface.spec
        val keyboardTop = s.keyboard.top ?: return RouteBuildContract.Hidden(HiddenReason.KEYBOARD_UNKNOWN)
        val m = s.petRadius + s.padding
        val holes = s.cutouts.map { it.bounds }.toMutableList()
        val keyboard = s.keyboard.bounds
        if (keyboard != null) holes.add(keyboard)
        val blocked = holes.map { RectDp(it.left - m, it.top - m, it.right + m, it.bottom + m) }.distinct()
        val c = s.corners
        val radii = doubleArrayOf(c.topLeft, c.topRight, c.bottomRight, c.bottomLeft)
        // Fit incompatible reported radii by a single scale, preserving their ratios.
        var scale = 1.0
        for (e in 0..3) {
            val pair = radii[e] + radii[(e + 1) % 4]
            val span = if (e % 2 == 0) s.width else s.height
            if (pair > span) scale = min(scale, span / pair)
        }
        for (e in 0..3) radii[e] *= scale
        // An inscribed square keeps even the padded sprite's outermost vertex safe.
        fun inset(edge: Int, system: Double, gesture: Double): Double {
            val physical = max(radii[edge], radii[(edge + 1) % 4])
            return m + max(max(system, gesture), physical * (1 - sqrt(.5)))
        }
        val sys = s.systemInsets
        val g = s.gestureInsets
        val bottom = s.height - inset(2, sys.bottom, g.bottom)
        val limits = RectDp(inset(3, sys.left, g.left), inset(0, sys.top, g.top),
            s.width - inset(1, sys.right, g.right), if (keyboard == null) min(bottom, keyboardTop - m) else bottom)
        if (!limits.usable) return RouteBuildContract.Hidden(HiddenReason.TOO_NARROW)
        if (blocked.isEmpty()) return RouteBuildContract.Ready(Loop(s, outline(limits, radii, blocked), limits, blocked))

        // Prefer the largest pane but retain alternatives: a floating keyboard
        // can occupy all of one pane while the other remains usable.
        val candidates = PriorityQueue(compareByDescending<RectDp> { it.width * it.height }
            .thenBy { it.top }.thenBy { it.left })
        val seen = HashSet<RectDp>()
        candidates.add(limits)
        while (candidates.isNotEmpty()) {
            val box = candidates.remove()
            val parts = outline(box, radii, blocked)
            val hit = blocked.firstOrNull { hole -> parts.any { it.overlaps(hole) } }
                ?: return RouteBuildContract.Ready(Loop(s, parts, limits, blocked))
            for (pane in listOf(box.copy(left = hit.right + GAP), box.copy(right = hit.left - GAP),
                    box.copy(top = hit.bottom + GAP), box.copy(bottom = hit.top - GAP))) {
                if (pane.usable && seen.add(pane)) candidates.add(pane)
            }
        }
        return RouteBuildContract.Hidden(HiddenReason.OCCLUDED)
    }
}

private class Pen(var x: Double, var y: Double) {
    val parts = ArrayList<Piece>()
    var edge = 0
    private var direction = 0

    fun line(length: Double, phase: ActionPhase = ActionPhase.RUN, radius: Double = 0.0) {
        if (length <= 1e-8) return
        val part = Piece(edge, parts.lastOrNull()?.end ?: 0.0, length, x, y,
            dx[direction], dy[direction], radius, phase)
        parts.add(part)
        x = part.endX
        y = part.endY
    }

    fun turn(r: Double, phase: ActionPhase = ActionPhase.RUN) {
        line(abs(r) * PI / 2, phase, r)
        direction = (direction + if (r > 0) 1 else 3) % 4
    }
}

private class Notch(val from: Double, var to: Double, var depth: Double)

private fun outline(box: RectDp, corners: DoubleArray, holes: List<RectDp>): List<Piece> {
    val limit = min(72.0, min(box.width, box.height) / 4)
    val radii = DoubleArray(4) { min(limit, max(32.0, corners[it])) }
    val pen = Pen(box.left + radii[0], box.top)
    for (e in 0..3) {
        pen.edge = e
        val next = radii[(e + 1) % 4]
        val span = (if (e % 2 == 0) box.width else box.height) - radii[e] - next
        val room = if (e % 2 == 0) box.height else box.width
        val notches = ArrayList<Notch>()
        for (h in holes) {
            val u = (h.left - pen.x) * dx[e] + (h.top - pen.y) * dy[e]
            val v = (h.right - pen.x) * dx[e] + (h.bottom - pen.y) * dy[e]
            val a = (h.top - pen.y) * dx[e] - (h.left - pen.x) * dy[e]
            val b = (h.bottom - pen.y) * dx[e] - (h.right - pen.x) * dy[e]
            if (min(a, b) <= 0 && max(a, b) > 0 && max(u, v) > 0 && min(u, v) < span) {
                notches.add(Notch(min(u, v) - GAP, max(u, v) + GAP, max(a, b) + GAP))
            }
        }
        notches.sortBy { it.from }
        var cursor = 0.0
        var i = 0
        while (i < notches.size) {
            val n = notches[i++]
            while (i < notches.size && notches[i].from <= n.to + 64) {
                n.depth = max(n.depth, notches[i].depth)
                n.to = max(n.to, notches[i++].to)
            }
            val depth = n.depth + 6.0
            val shoulder = min(n.from - cursor, span - n.to)
            val r = min(16.0, min(depth, shoulder) / 2)
            if (r < 3 || depth > room * .4) continue
            pen.line(n.from - 2 * r - cursor)
            pen.turn(r)
            pen.line(depth - 2 * r)
            pen.turn(-r)
            pen.line(n.to - n.from, if (depth <= 72) ActionPhase.FLY else ActionPhase.RUN)
            pen.turn(-r)
            pen.line(depth - 2 * r)
            pen.turn(r)
            cursor = n.to + 2 * r
        }
        pen.line(span - cursor)
        pen.turn(next, ActionPhase.LAUNCH)
    }
    return pen.parts
}
