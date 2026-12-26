package vn.rongmay.core.path

import kotlin.math.*
import kotlin.random.Random
import kotlin.test.*

internal fun buildLoop(spec: SurfaceSpec): Loop {
    val surface = assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(spec)).surface
    return assertIs<RouteBuildContract.Ready>(RouteBuilder.build(surface)).route
}

internal fun screen(w: Double = 400.0, h: Double = 800.0, vararg holes: RectDp) = SurfaceSpec(
    w, h, CornerRadiiDp(36.0, 48.0, 24.0, 0.0), holes.map(::CutoutDp),
    InsetsDp(0.0, 24.0, 0.0, 28.0), InsetsDp(16.0, 0.0, 16.0, 18.0),
    KeyboardDp(h), 20.0, 4.0
)

class RandomRoutePropertyTest {
    private val seed = System.getenv("ROUTE_SEED")?.toInt() ?: 230045
    private val deep = System.getenv("ROUTE_DEEP") == "1"
    private val random = Random(seed)
    private val eps = 1e-6
    private val a = MutableRouteSample()
    private val b = MutableRouteSample()

    private fun generate(i: Int): SurfaceSpec {
        val w = random.nextDouble(340.0, 960.0)
        val h = when (i % 8) {
            0 -> w
            1 -> w * 4
            2 -> w * .88
            else -> random.nextDouble(560.0, 1400.0)
        }
        val x = w * random.nextDouble(.38, .62)
        val holes = when (i % 8) {
            1 -> if (i % 16 == 1) listOf(RectDp(0.0, h / 2 - 5, w, h / 2 + 5)) else emptyList()
            2 -> listOf(RectDp(w / 2 - 4, 0.0, w / 2 + 4, h))
            3 -> listOf(RectDp(x - 60, 20.0, x - 46, 36.0), RectDp(x + 46, 12.0, x + 60, 33.0))
            4 -> listOf(RectDp(x - 35, 0.0, x + 35, random.nextDouble(40.0, 132.0)))
            5 -> listOf(RectDp(0.0, h * .45, 52.0, h * .55))
            6 -> listOf(RectDp(w - 45, 30.0, w - 42, 30.01))
            else -> emptyList()
        }
        fun radius() = when (i % 7) {
            0 -> 0.0
            1 -> min(w, h) / 2
            else -> random.nextDouble(0.0, min(w, h) / 3)
        }
        return screen(w, h, *holes.toTypedArray()).copy(
            corners = CornerRadiiDp(radius(), radius(), radius(), radius()),
            petRadius = random.nextDouble(10.0, 25.0), padding = random.nextDouble(1.0, 7.0),
            systemInsets = InsetsDp(0.0, random.nextDouble(0.0, 32.0), 0.0, 26.0),
            gestureInsets = InsetsDp(18.0, 0.0, random.nextDouble(0.0, 24.0), 14.0),
            keyboard = when (i % 8) {
                0 -> KeyboardDp(.55 * h, RectDp(.36 * w, .55 * h, .96 * w, .74 * h))
                7 -> KeyboardDp(h / 2)
                else -> KeyboardDp(h)
            }
        )
    }

    // A line or quarter circle is monotone on both axes. Bound its entire swept
    // padded sprite by the endpoint box, subdividing arcs for physical corners.
    private fun sweep(s: SurfaceSpec, route: Loop, start: Double, end: Double, depth: Int = 0) {
        route.sampleAt(start, a)
        route.sampleAt(end, b)
        val m = s.petRadius + s.padding
        val l = min(a.x, b.x) - m + eps
        val t = min(a.y, b.y) - m + eps
        val r = max(a.x, b.x) + m - eps
        val d = max(a.y, b.y) + m - eps
        check(l >= max(s.systemInsets.left, s.gestureInsets.left) && t >= max(s.systemInsets.top, s.gestureInsets.top))
        check(r <= s.width - max(s.systemInsets.right, s.gestureInsets.right))
        check(d <= s.height - max(s.systemInsets.bottom, s.gestureInsets.bottom))
        val ime = s.keyboard.bounds
        if (ime == null) check(d <= s.keyboard.top!!)
        else with(ime) { check(r <= left || l >= right || d <= top || t >= bottom) }
        for (hole in s.cutouts) with(hole.bounds) { check(r <= left || l >= right || d <= top || t >= bottom) }
        fun inside(x: Double, y: Double, radius: Double) =
            hypot(max(0.0, radius - x), max(0.0, radius - y)) <= radius + eps
        with(s.corners) {
            if (inside(l, t, topLeft) && inside(s.width - r, t, topRight) &&
                inside(l, s.height - d, bottomLeft) && inside(s.width - r, s.height - d, bottomRight)) return
        }
        check(depth < 18) { "rounded screen boundary" }
        val mid = (start + end) / 2
        sweep(s, route, start, mid, depth + 1)
        sweep(s, route, mid, end, depth + 1)
    }

    @Test fun sevenPropertiesOnTenThousandUsableSurfaces() {
        repeat(10_000) { i ->
            val spec = generate(i)
            try {
                verify(spec)
            } catch (failure: Throwable) {
                throw AssertionError("seed=$seed case=$i $spec", failure)
            }
        }
    }

    private fun verify(spec: SurfaceSpec) {
        val loop = buildLoop(spec)
        val length = loop.totalLengthDp
        check(length.isFinite() && length > 0)
        val hot = HotPath(loop)
        for (part in loop.parts) {
            sweep(spec, loop, part.start, part.end)
            check(hot.sampleAt(part.start - 1e-7, a) && hot.sampleAt(part.start + 1e-7, b))
            check(hypot(a.tangentX - b.tangentX, a.tangentY - b.tangentY) < 1e-4)
            check(hypot(a.x - b.x, a.y - b.y) < eps)
            check(abs(hypot(a.tangentX, a.tangentY) - 1) < eps)
            val d = random.nextDouble(part.start, part.end)
            check(hot.sampleAt(d, a) && hot.sampleAt(d + length, b))
            check(hypot(a.x - b.x, a.y - b.y) < eps)
            check(loop.clear(a.x, a.y)) { "unsafe to release on part ${part.start}" }
            val saved = loop.locationAt(d)
            check(hot.sampleAt(loop.distanceAt(saved), b))
            check(hypot(a.x - b.x, a.y - b.y) < eps)
        }
        val start = random.nextDouble(length)
        val speed = if (random.nextBoolean()) 1100.0 else -random.nextDouble(700.0, 1100.0)
        val run = loop.fling(0L, start, speed)
        val stop = run.durationNanos
        check(stop in 1..60_000_000_000L)
        fun sample(time: Long, p: MutableRouteSample) {
            check(run.sample(time, p))
            check(p.x.isFinite() && p.y.isFinite() && abs(p.velocityDpPerSecond) <= 1100.0 + eps)
            check(p.phaseProgress in 0.0..1.0 && p.heightDp.isFinite() && p.shadow in 0.0..1.0)
        }
        for (leg in run.legs) {
            val t = (leg.endTime * 1e9).toLong()
            sample(t - 1, a)
            sample(t + 1, b)
            check(abs(a.velocityDpPerSecond - b.velocityDpPerSecond) < .1) { "before=${a.velocityDpPerSecond} after=${b.velocityDpPerSecond} t=$t legs=" + run.legs.joinToString { "${it.phase} ${it.delta}dp ${it.duration}s" } }
            sample(max(0L, t - 500_000), a)
            sample(t + 500_000, b)
            check(hypot(a.x - b.x, a.y - b.y) <= 1.1 + eps)
        }
        verifyMotion(run, 0, sign(speed), fresh = true)
        val change = random.nextLong(stop)
        val resized = buildLoop(generate(random.nextInt(8)))
        resize(run, change, resized, sign(speed))
        repeat(16) {
            val time = random.nextLong(stop)
            sample(time, a)
            sample(time + 1_000_000L, b)
            check(hypot(a.x - b.x, a.y - b.y) <= 1.1 + eps)
        }
        sample(stop, a)
        sample(Long.MAX_VALUE, b)
        check(a.velocityDpPerSecond == 0.0 && a.phase == ActionPhase.BIND && a.x == b.x && a.y == b.y)
        check(!loop.sampleAt(Double.NaN, b) && !loop.sampleAt(Double.POSITIVE_INFINITY, b))
    }

    private val ms = 1_000_000L
    private val point = MutableRouteSample()
    private val previous = MutableRouteSample()

    // Probe the immutable future to rest without advancing the event clock.
    private fun verifyMotion(m: Motion, now: Long, direction: Double, fresh: Boolean = false) {
        val stop = m.startedAtNanos + m.durationNanos
        check(m.durationNanos in 0..60_000_000_000L)
        val s = m.loop.spec
        val margin = s.petRadius + s.padding - eps
        val left = max(s.systemInsets.left, s.gestureInsets.left) + margin
        val right = s.width - max(s.systemInsets.right, s.gestureInsets.right) - margin
        val top = max(s.systemInsets.top, s.gestureInsets.top) + margin
        val bottom = min(s.height - max(s.systemInsets.bottom, s.gestureInsets.bottom),
            if (s.keyboard.bounds == null) s.keyboard.top!! else s.height) - margin
        val holes = s.cutouts.map { it.bounds } + listOfNotNull(s.keyboard.bounds)
        fun inside(x: Double, y: Double, radius: Double): Boolean {
            if (x >= radius || y >= radius) return true
            return (radius-x).pow(2) + (radius-y).pow(2) <= radius * radius + eps
        }
        var slow = 0L
        var lastDirection = 0.0
        var travel = 0.0
        var t = now
        check(m.sample(t, point))
        while (true) {
            val x = point.x
            val y = point.y
            val h = point.heightDp
            val v = point.velocityDpPerSecond
            check(x in left..right && y in top..bottom)
            with(s.corners) {
                check(inside(x-margin, y-margin, topLeft) && inside(s.width-x-margin, y-margin, topRight) &&
                    inside(x-margin, s.height-y-margin, bottomLeft) &&
                    inside(s.width-x-margin, s.height-y-margin, bottomRight))
            }
            for (i in holes.indices) with(holes[i]) {
                check(x + margin <= this.left || x - margin >= this.right || y + margin <= this.top || y - margin >= this.bottom)
            }
            check(abs(v) <= 1100 + eps && point.phaseProgress in 0.0..1.0) { "v=$v t=$t" }
            check(h in 0.0..16.0 && point.shadow in 0.0..1.0 && point.wingBeat.isFinite())
            check(point.alpha in 0.0..1.0)
            if (t >= stop) break
            val step = min(ms, stop - t)
            if (point.phase != ActionPhase.DOCK && v != 0.0) {
                lastDirection = sign(v)
                if (lastDirection == direction) travel += abs(v) * step / 1e9
            }
            slow = if (abs(v) < 100) slow + step else 0L
            check(slow <= 200 * ms) { "crawl v=$v phase=${point.phase} t=$t" }
            t += step
            check(m.sample(t, point))
            check(hypot(point.x-x, point.y-y) <= 1.1 + eps) { "jump at $t" }
            check(abs(point.heightDp - h) <= 1.1 + eps) { "height $h -> ${point.heightDp} at $t" }
        }
        check(point.velocityDpPerSecond == 0.0 && point.phase in setOf(ActionPhase.BIND, ActionPhase.PARKED))
        check(direction == 0.0 || lastDirection == direction) { "lost fling $direction -> $lastDirection" }
        if (fresh && direction != 0.0) check(travel > 20.0) { "fling travelled only $travel dp" }
        check(m.sample(Long.MAX_VALUE, previous) && previous.x == point.x && previous.y == point.y)
    }

    private fun resize(m: Motion, now: Long, target: Loop, direction: Double): Motion {
        for (part in target.parts) sweep(target.spec, target, part.start, part.end)
        check(m.sample(now, previous))
        val (projection, next) = m.resize(now, target)
        check(projection.fromX == previous.x && projection.fromY == previous.y)
        check(next.sample(now, point))
        check(hypot(point.x - projection.toX, point.y - projection.toY) < eps)
        if (previous.phase != ActionPhase.DOCK)
            check(abs(previous.velocityDpPerSecond - point.velocityDpPerSecond) < eps)
        check(abs(previous.heightDp - point.heightDp) < eps) { "resize height" }
        verifyMotion(next, now, direction)
        return next
    }

    private fun redirect(m: Motion, now: Long, direction: Double): Motion {
        check(m.sample(now, previous))
        m.loop.sampleAt(m.loop.distanceAt(EdgeLocation(previous.edge, previous.edgeFraction)), point)
        val speed = direction * random.nextDouble(700.0, 1100.0)
        val next = m.redirect(now, point.tangentX * speed, point.tangentY * speed, 50.0)
        check(next.sample(now, point))
        check(hypot(point.x - previous.x, point.y - previous.y) < eps) { "jump on redirect ${previous.phase}" }
        check(abs(point.heightDp - previous.heightDp) < eps) { "redirect height ${previous.heightDp} -> ${point.heightDp}" }
        check(hypot(point.vx - previous.vx, point.vy - previous.vy) < eps) { "redirect velocity" }
        verifyMotion(next, now, direction, fresh = true)
        return next
    }

    private fun cases(count: Int, body: (Int) -> Unit) {
        repeat(count) { i ->
            try {
                body(i)
            } catch (failure: Throwable) {
                throw AssertionError("seed=$seed case=$i", failure)
            }
        }
    }

    private fun release(loop: Loop, now: Long, direction: Double): Motion {
        val line = loop.parts.filter { it.radius == 0.0 }.maxBy { it.length }
        loop.sampleAt(line.start + line.length * random.nextDouble(.25, .75), point)
        var offset = random.nextDouble(5.0, 100.0)
        while (!loop.clear(point.x + point.inwardX * offset, point.y + point.inwardY * offset, point.x, point.y)) {
            offset /= 2
            check(offset > eps) { "no safe starting point for release" }
        }
        val x = point.x + point.inwardX * offset
        val y = point.y + point.inwardY * offset
        loop.sampleAt(loop.nearest(x, y), point)
        val speed = if (direction == 0.0) random.nextDouble(-49.0, 49.0) else direction * random.nextDouble(60.0, 1500.0)
        val m = loop.release(x, y, speed * point.tangentX, speed * point.tangentY, 50.0, false, now)
        check(m.sample(now, point) && hypot(x - point.x, y - point.y) < eps)
        verifyMotion(m, now, direction, fresh = true)
        return m
    }

    @Test fun redirectWhileDocking() = cases(100) {
        val m = release(buildLoop(generate(it)), 0, 1.0)
        redirect(m, random.nextLong(1, 110) * ms, if (random.nextBoolean()) 0.0 else -1.0)
    }

    @Test fun resizeWhileDocking() = cases(100) {
        val m = release(buildLoop(generate(it)), 0, -1.0)
        resize(m, random.nextLong(1, 110) * ms, buildLoop(generate(it + 1)), -1.0)
    }

    @Test fun resizeWhileReversing() = cases(100) {
        val loop = buildLoop(screen(random.nextDouble(380.0, 560.0), random.nextDouble(800.0, 1300.0)))
        val m = loop.fling(0, loop.distanceAt(EdgeLocation(1, .25)), random.nextDouble(700.0, 1100.0))
        verifyMotion(m, 0, 1.0)
        val back = redirect(m, 20 * ms, -1.0)
        resize(back, random.nextLong(21, 99) * ms, buildLoop(generate(it)), -1.0)
    }

    @Test fun accelerateJustBeforeRest() = cases(if (deep) 10_000 else 1000) {
        val loop = buildLoop(screen(400.0, 900.0))
        val m = loop.fling(0, random.nextDouble(985.0, 989.0), 900.0)
        verifyMotion(m, 0, 1.0)
        redirect(m, m.durationNanos - random.nextLong(1, 5) * ms, 1.0)
    }

    private enum class Action { RELEASE, FLING, BACKWARD, STOP, FORWARD, RESIZE, KEYBOARD, HOLD, SKIP }

    @Test fun randomActionChains() {
        val seen = Action.entries.associateWith { mutableSetOf<ActionPhase>() }
        cases(10_000) { index ->
            var loop = buildLoop(generate(index))
            var m = loop.demo(0)
            var direction = 1.0
            var now = 0L
            check(m.sample(0, a))
            verifyMotion(m, now, direction, fresh = true)
            check(hypot(point.x - a.x, point.y - a.y) < eps)
            if (index % 10 == 0) {
                // Reduced motion cross-fades two stationary poses. The source
                // must still be the pose that was just released.
                m = loop.release(a.x, a.y, 900 * a.tangentX, 900 * a.tangentY, 50.0, true, now)
                check(m.sample(now, point) && point.phase == ActionPhase.FADE)
                check(point.fadeFromX == a.x && point.fadeFromY == a.y && point.alpha == 0.0)
                direction = 0.0
                verifyMotion(m, now, direction)
            }
            repeat(if (deep) 24 else 8) {
                val end = m.startedAtNanos + m.durationNanos
                now += random.nextLong(max(1L, end - now + 1))
                check(m.sample(now, point))
                val action = Action.entries.random(random)
                seen.getValue(action).add(point.phase)
                if (now >= end) direction = 0.0
                when (action) {
                    Action.RELEASE, Action.FLING -> {
                        direction = if (action == Action.FLING) 1.0 else 0.0
                        m = release(loop, now, direction)
                    }
                    Action.BACKWARD, Action.STOP, Action.FORWARD -> {
                        direction = when (action) {
                            Action.BACKWARD -> -1.0
                            Action.FORWARD -> 1.0
                            else -> 0.0
                        }
                        m = redirect(m, now, direction)
                    }
                    Action.RESIZE, Action.KEYBOARD -> {
                        val s = loop.spec
                        val target = if (action == Action.RESIZE) generate(random.nextInt(16)) else
                            s.copy(keyboard = KeyboardDp(if (s.keyboard.top == s.height) s.height * .65 else s.height))
                        loop = buildLoop(target)
                        m = resize(m, now, loop, direction)
                    }
                    Action.HOLD -> {
                        val caught = m.capture(now)
                        now += random.nextLong(1, 800) * ms
                        m = m.resume(caught.time, now)
                        check(m.sample(now, previous) && previous.x == caught.x && previous.y == caught.y &&
                            previous.phase == caught.phase && previous.heightDp == point.heightDp)
                        verifyMotion(m, now, direction)
                    }
                    Action.SKIP -> {
                        val skipped = m.capture(now + 2000 * ms)
                        repeat(2000) {
                            now += ms
                            check(m.sample(now, point))
                        }
                        check(skipped.x == point.x && skipped.y == point.y && skipped.phase == point.phase &&
                            skipped.vx == point.vx && skipped.vy == point.vy && skipped.progress == point.phaseProgress)
                        if (now >= end) direction = 0.0
                        verifyMotion(m, now, direction)
                    }
                }
            }
        }
        val phases = ActionPhase.entries - ActionPhase.HIDDEN
        seen.forEach { action, covered ->
            check(covered.containsAll(phases)) { "action=$action missing=${phases - covered}" }
        }
        println("seed=$seed deep=$deep chains=10000 actions=${if (deep) 240000 else 80000}")
    }
}
