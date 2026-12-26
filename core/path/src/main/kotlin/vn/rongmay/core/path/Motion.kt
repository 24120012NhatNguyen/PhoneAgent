package vn.rongmay.core.path

import kotlin.math.*

private const val NS = 1_000_000_000.0
private const val EPS = 1e-7

/** Integrate two linear speed ramps around a constant middle speed. */
internal data class Leg(
    val startTime: Double, val duration: Double, val start: Double, val delta: Double,
    val phase: ActionPhase, val v0: Double, val v1: Double
) {
    val endTime = startTime + duration
    private val average = abs(delta) / duration
    private val ramp = if (v1 == 0.0 && abs(2 * average - v0) < EPS) .5
        else min(.15, average / max(1.0, v0 + v1))
    private val cruise = (average - ramp * (v0 + v1) / 2) / (1 - ramp)

    fun write(loop: Loop, time: Double, out: MutableRouteSample): Double {
        val t = ((time - startTime) / duration).coerceIn(0.0, 1.0)
        val remaining = 1 - t
        val speed: Double
        val area: Double
        when {
            t < ramp -> {
                speed = v0 + (cruise - v0) * t / ramp
                area = (speed + v0) * t / 2
            }
            remaining < ramp -> {
                speed = v1 + (cruise - v1) * remaining / ramp
                area = average - (speed + v1) * remaining / 2
            }
            else -> {
                speed = cruise
                area = cruise * t + (v0 - cruise) * ramp / 2
            }
        }
        val distance = start + sign(delta) * area * duration
        loop.sampleAt(distance, out)
        out.velocityDpPerSecond = sign(delta) * speed
        out.phase = phase
        out.phaseProgress = t
        // A clipped jump must not compress a full vertical arc into a few ms.
        val arch = sin(PI * t) * min(1.0, duration / .08)
        // Height is perpendicular to the display. Never add it to the centre.
        when (phase) {
            ActionPhase.LAUNCH -> out.heightDp = 12 * arch
            ActionPhase.LAND -> out.heightDp = 3 * arch
            ActionPhase.FLY -> {
                out.heightDp = 16 * arch
                out.wingBeat = sin(4 * PI * t)
            }
            else -> Unit
        }
        out.shadow = 1 - out.heightDp / 24
        return distance
    }
}

private class Stretch(val length: Double, val phase: ActionPhase, val duration: Double) {
    val average = length / duration
}

/** Split a single lap at action boundaries, in traversal order. */
private fun Loop.stretches(origin: Double, direction: Int, speed: Double, budget: Double, exact: Boolean): List<Stretch> {
    val result = ArrayList<Stretch>()
    var remaining = if (exact) budget else totalLengthDp
    val first = index(origin)
    val forward = direction > 0
    for (offset in 0..parts.size) {
        val piece = parts[(first + direction * offset + parts.size) % parts.size]
        val edge = piece.edge
        val begin = starts[edge]
        val corner = parts[index(starts[edge + 1] - EPS)].start
        val straight = corner - begin
        val low = if (forward && offset == 0 || !forward && offset == parts.size) origin else piece.start
        val high = if (!forward && offset == 0 || forward && offset == parts.size) origin else piece.end
        val launch = piece.phase == ActionPhase.LAUNCH
        val base = if (forward) low - begin else corner - high
        val end = base + high - low
        var at = base
        while (end - at > EPS && remaining > EPS) {
            val retract = straight - min(40.0, straight * .75)
            val land = if (retract <= 44.0) retract else 32.0
            val phase = when {
                launch || piece.phase == ActionPhase.FLY -> piece.phase
                at < land - EPS && (result.isNotEmpty() || offset != 0) -> ActionPhase.LAND
                at >= retract - EPS -> ActionPhase.RETRACT
                else -> ActionPhase.RUN
            }
            val boundary = when (phase) {
                ActionPhase.LAND -> land
                ActionPhase.RUN -> retract
                else -> end
            }
            val length = min(remaining, min(boundary, end) - at)
            val previous = result.lastOrNull()
            val merged = if (previous?.phase == phase) result.removeAt(result.lastIndex).length + length else length
            val seconds = when (phase) {
                ActionPhase.RETRACT -> .080 * merged / (straight - retract)
                ActionPhase.LAUNCH -> .220 * merged / piece.length
                ActionPhase.LAND -> .080 * merged / land
                ActionPhase.FLY -> merged * max(.24 / piece.length, 1.0 / 800)
                else -> merged / speed
            }
            result.add(Stretch(merged, phase, seconds))
            remaining -= length
            at += length
        }
        if (remaining <= EPS) break
    }
    if (!exact && budget < totalLengthDp) {
        // Finish a jump or flight before binding. Avoid a microscopic braking
        // interval when the target falls just beyond an action boundary.
        var left = budget
        for (i in result.indices) {
            val section = result[i]
            if (left <= section.length) {
                if (section.phase == ActionPhase.RETRACT || section.phase == ActionPhase.LAUNCH) {
                    left = 0.0
                    continue
                }
                if (section.phase == ActionPhase.RUN) {
                    if (left < 32 && i > 0) return result.take(i)
                    val travel = max(left, min(32.0, section.length))
                    result[i] = Stretch(travel, section.phase, travel / speed)
                }
                return result.take(i + 1)
            }
            left -= section.length
        }
    }
    return result
}

/** A straight approach is allowed only after checking the full swept box. */
internal class Approach(val x: Double, val y: Double, val distance: Double, val length: Double) {
    val nanos = ceil(max(.14, 1.5 * length / 1100) * NS).toLong()

    fun write(loop: Loop, elapsed: Long, out: MutableRouteSample) {
        loop.sampleAt(distance, out)
        val t = elapsed.toDouble() / nanos
        val u = t * t * (3 - 2 * t)
        val dx = out.x - x
        val dy = out.y - y
        out.x = x + u * dx
        out.y = y + u * dy
        out.tangentX = dx / length
        out.tangentY = dy / length
        out.velocityDpPerSecond = length * 6 * t * (1 - t) * NS / nanos
        out.phase = ActionPhase.DOCK
        out.phaseProgress = t
    }
}

public class Motion internal constructor(
    public val loop: Loop, public val startedAtNanos: Long, internal val legs: List<Leg>,
    private val destination: Double, private val intent: Double, private val fade: Boolean = false,
    private val approach: Approach? = null, private val offsetNanos: Long = 0L,
    private val airborne: MutableRouteSample? = null
) {
    private val dockNanos = if (fade) 0L else approach?.nanos ?: 0L
    public val durationNanos: Long = (if (fade) 200_000_000L else
        ceil((legs.lastOrNull()?.endTime ?: 0.0) * NS).toLong() + dockNanos) - offsetNanos

    public fun sample(time: Long, out: MutableRouteSample): Boolean {
        val elapsed = time - startedAtNanos
        if (time < startedAtNanos || elapsed < 0) return false
        if (elapsed >= durationNanos || fade) {
            loop.sampleAt(destination, out)
            out.phaseProgress = 1.0
            if (elapsed < durationNanos) {
                out.phase = ActionPhase.FADE
                out.phaseProgress = (elapsed + offsetNanos) / 200_000_000.0
                out.alpha = out.phaseProgress
                out.fadeFromX = approach?.x ?: out.x
                out.fadeFromY = approach?.y ?: out.y
            } else if (legs.isEmpty() && !fade) out.phase = ActionPhase.PARKED
            return true
        }
        val playhead = elapsed + offsetNanos
        if (playhead < dockNanos) {
            checkNotNull(approach).write(loop, playhead, out)
            return true
        }
        val seconds = (playhead - dockNanos) / NS
        var lo = 0
        var hi = legs.lastIndex
        while (lo < hi) {
            val mid = (lo + hi) ushr 1
            if (seconds < legs[mid].endTime) hi = mid else lo = mid + 1
        }
        legs[lo].write(loop, seconds, out)
        if (airborne != null && seconds < .08) {
            val t = seconds / .08
            val mix = t * t * (3 - 2 * t)
            out.heightDp = airborne.heightDp * (1 - mix) + out.heightDp * mix
            out.wingBeat = airborne.wingBeat * (1 - mix) + out.wingBeat * mix
            out.shadow = 1 - out.heightDp / 24
            if (out.phase == ActionPhase.RUN) {
                out.phase = airborne.phase
                out.phaseProgress = airborne.phaseProgress + (1 - airborne.phaseProgress) * t
            }
        }
        return true
    }

    /** Capture once on touch-down. The immutable pose can outlive the drawing buffer. */
    public fun capture(time: Long): Capture {
        val p = MutableRouteSample()
        require(sample(time, p)) { "Thời điểm bắt nằm trước lúc thả." }
        return Capture(time, p.x, p.y, p.vx, p.vy, p.phase, p.phaseProgress, EdgeLocation(p.edge, p.edgeFraction))
    }

    /** Resume the very same timeline after the hold. */
    public fun resume(caughtAt: Long, releasedAt: Long): Motion {
        require(releasedAt >= caughtAt && caughtAt >= startedAtNanos && caughtAt - startedAtNanos >= 0)
        return Motion(loop, releasedAt, legs, destination, intent, fade, approach,
            offsetNanos + min(durationNanos, caughtAt - startedAtNanos), airborne)
    }

    public fun redirect(time: Long, vx: Double, vy: Double, threshold: Double): Motion {
        val p = MutableRouteSample()
        require(sample(time, p))
        if (p.phase == ActionPhase.DOCK) {
            // The current tangent points at the rim. Apply the gesture along
            // the rim and keep the unfinished approach on its original clock.
            val dock = checkNotNull(approach)
            loop.sampleAt(dock.distance, p)
            val speed = p.along(vx, vy, threshold)
            return loop.plan(time, dock.distance, speed, 0.0, approach = dock,
                offset = offsetNanos + (time - startedAtNanos))
        }
        val speed = p.along(vx, vy, threshold)
        val at = loop.distanceAt(EdgeLocation(p.edge, p.edgeFraction))
        return loop.plan(time, at, speed, p.velocityDpPerSecond, pose = p)
    }

    public fun resize(time: Long, target: Loop): Reflow {
        val p = MutableRouteSample()
        require(sample(time, p))
        val from = EdgeLocation(p.edge, p.edgeFraction)
        if (target.spec == loop.spec) {
            return Reflow(Projection(from, from, 0L, p.x, p.y, p.x, p.y), this)
        }
        val d = target.distanceAt(from)
        val q = MutableRouteSample()
        target.sampleAt(d, q)
        val projection = Projection(from, target.locationAt(d), 80_000_000L, p.x, p.y, q.x, q.y)
        val elapsed = time - startedAtNanos
        if (legs.isEmpty() || elapsed >= durationNanos) return Reflow(projection, target.fling(time, d, 0.0))
        // Docking has no velocity along the rim yet. The projection finishes
        // the approach, leaving the entire gesture to play.
        if (p.phase == ActionPhase.DOCK) return Reflow(projection, target.plan(time, d, intent, 0.0))

        val played = elapsed + offsetNanos - dockNanos
        val seconds = played / NS
        val leg = legs.first { seconds < it.endTime }
        val here = leg.write(loop, seconds, q)
        val finish = legs.last().let { it.start + it.delta }
        if (abs(finish - here) <= 1100 * .08 || leg === legs.last() && abs(leg.delta) <= 250) {
            // Keep the stop and its descent intact. Replanning the last 88 dp
            // at top speed could cut the 80 ms descent short.
            val shift = d - here
            return Reflow(projection, Motion(target, time, legs.map { it.copy(start = it.start + shift) },
                finish + shift, intent, offsetNanos = played, airborne = airborne))
        }
        // A reversal still has the old sign while braking. Only count
        // distance after the turning point against the pending gesture.
        val braking = leg.delta * intent < 0
        val left = if (braking) abs(finish - leg.start - leg.delta) else abs(finish - here)
        return Reflow(projection, target.plan(time, d, intent, p.velocityDpPerSecond,
            remaining = left, brake = if (braking) leg.endTime - seconds else .08, pose = p))
    }
}

public data class Capture(
    public val time: Long, public val x: Double, public val y: Double,
    public val vx: Double, public val vy: Double, public val phase: ActionPhase,
    public val progress: Double, public val location: EdgeLocation
)

public data class Reflow(public val projection: Projection, public val motion: Motion)

private fun MutableRouteSample.along(vx: Double, vy: Double, threshold: Double): Double {
    require(vx.isFinite() && vy.isFinite() && threshold.isFinite() && threshold >= 0) { "Vận tốc thả không hợp lệ." }
    val along = vx * tangentX + vy * tangentY
    require(along.isFinite()) { "Vận tốc dọc cạnh quá lớn." }
    return if (abs(along) <= threshold) 0.0 else sign(along) * abs(along).coerceIn(700.0, 1100.0)
}

public fun Loop.release(x: Double, y: Double, vx: Double, vy: Double, threshold: Double,
                        reduced: Boolean, time: Long): Motion {
    val d = nearest(x, y)
    val p = MutableRouteSample()
    sampleAt(d, p)
    val speed = p.along(vx, vy, threshold)
    val length = hypot(p.x - x, p.y - y)
    val safe = clear(x, y)
    val from = Approach(if (safe) x else p.x, if (safe) y else p.y, d, length)
    if (reduced || safe && !clear(x, y, p.x, p.y)) {
        return plan(time, d, speed, speed, reduced = true, approach = from)
    }
    if (length > EPS && safe) return plan(time, d, speed, 0.0, approach = from)
    return plan(time, d, speed, speed)
}

public fun Loop.fling(time: Long, distance: Double, velocity: Double): Motion {
    require(distance.isFinite() && velocity.isFinite()) { "Vị trí hoặc vận tốc hất không hợp lệ." }
    val speed = if (abs(velocity) < 1) 0.0 else sign(velocity) * abs(velocity).coerceIn(700.0, 1100.0)
    return plan(time, wrap(distance), speed, speed)
}

public fun Loop.demo(time: Long): Motion {
    // Keep the lap seam on a straight run so that no flight is split in two.
    val line = parts.filter { it.radius == 0.0 && it.phase == ActionPhase.RUN }.maxByOrNull { it.length }
    val start = if (line == null) 0.0 else line.start + line.length / 2
    return plan(time, start, 900.0, 0.0, demo = true)
}

private fun Loop.plan(time: Long, distance: Double, speed: Double, initial: Double,
                      demo: Boolean = false, reduced: Boolean = false, approach: Approach? = null,
                      offset: Long = 0L, remaining: Double? = null, brake: Double = .08,
                      pose: MutableRouteSample? = null): Motion {
    val legs = ArrayList<Leg>()
    var at = distance
    var v = abs(initial)
    fun add(duration: Double, delta: Double, phase: ActionPhase, endSpeed: Double) {
        legs.add(Leg(legs.lastOrNull()?.endTime ?: 0.0, duration, at, delta, phase, v, endSpeed))
        at += delta
        v = endSpeed
    }
    val airborne = pose?.takeIf { it.heightDp > 0 }
    if (initial != 0.0 && initial * speed <= 0 || speed == 0.0 && airborne != null) {
        add(brake, initial * brake / 2, ActionPhase.RUN, 0.0)
    }
    if (speed != 0.0) {
        val direction = sign(speed).toInt()
        val budget = if (demo) totalLengthDp else min(totalLengthDp, remaining ?: (abs(speed) * 1.2))
        val lap = stretches(wrap(at), direction, abs(speed), budget, remaining != null)
        val sections = if (!demo && remaining == null && budget == totalLengthDp) {
            // The starting action can be split across the seam of a short lap.
            lap.take(lap.indexOfLast { it.phase == ActionPhase.LAND && it.duration >= .079 } + 1)
                .ifEmpty { lap.dropLast(1) }
        } else lap
        for ((i, section) in sections.withIndex()) {
            // Sub-frame stretches have no room to brake. Carry the entry
            // velocity across that fraction and brake on the following leg.
            if (i < sections.lastIndex && section.duration < .016 && v >= 100) {
                add(section.length / v, direction * section.length, section.phase, v)
                continue
            }
            val next = sections.getOrNull(i + 1)
            val exit = if (next == null) 0.0 else min(section.average, next.average)
            // On a straight the requested speed is the plateau, not the
            // average. Include the area lost in both 15% ramps in the clock.
            val duration = when {
                section.phase != ActionPhase.RUN -> section.duration
                next == null && v >= 500 && section.length <= 250 -> 2 * section.length / v
                else -> section.length / (.85 * abs(speed) + .075 * (v + exit))
            }
            add(duration, direction * section.length, section.phase, exit)
        }
    }
    return Motion(this, time, if (reduced) emptyList() else legs, if (demo) distance else at, speed, reduced, approach, offset, airborne)
}
