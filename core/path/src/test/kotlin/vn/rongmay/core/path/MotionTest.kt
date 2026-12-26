package vn.rongmay.core.path

import kotlin.math.*
import kotlin.test.*

class MotionTest {
    private val spec = screen()
    private val loop = buildLoop(spec)
    private val p = MutableRouteSample()
    private val q = MutableRouteSample()

    @Test fun hiddenAndRejectedAreDistinct() {
        fun reason(s: SurfaceSpec): HiddenReason {
            val validated = assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(s))
            return assertIs<RouteBuildContract.Hidden>(RouteBuilder.build(validated.surface)).reason
        }
        assertEquals(HiddenReason.KEYBOARD_UNKNOWN, reason(spec.copy(keyboard = KeyboardDp(null))))
        assertEquals(HiddenReason.TOO_NARROW, reason(spec.copy(width = 50.0)))
        assertEquals(HiddenReason.OCCLUDED, reason(screen(400.0, 800.0, RectDp(0.0, 0.0, 400.0, 800.0))))
        assertIs<SurfaceBuild.Rejected>(SurfaceValidator.validate(spec.copy(keyboard = KeyboardDp(12.0, RectDp(0.0, 2.0, 4.0, 5.0)))))
    }

    @Test fun cutoutLeavesBothShouldersAndTwoWingBeats() {
        val route = buildLoop(screen(480.0, 800.0, RectDp(205.0, 0.0, 275.0, 52.0)))
        val demo = route.fling(0, 0.0, 900.0)
        val fly = demo.legs.single { it.phase == ActionPhase.FLY }
        route.sampleAt(0.0, p)
        assertEquals(48.0, p.y)
        for (i in 1..7 step 2) {
            demo.sample(((fly.startTime + fly.duration * i / 8) * 1e9).roundToLong(), p)
            assertTrue(p.heightDp > 0 && p.shadow < 1 && p.y > 76.0)
            assertEquals(if (i % 4 == 1) 1.0 else -1.0, p.wingBeat, 1e-7)
        }
        val deep = buildLoop(screen(480.0, 800.0, RectDp(205.0, 0.0, 275.0, 160.0)))
        assertTrue(deep.parts.none { it.phase == ActionPhase.FLY })
        deep.sampleAt(0.0, q)
        assertEquals(48.0, q.y)
        assertTrue(deep.parts.any { it.edge == 0 && it.y >= 184.0 })
    }

    @Test fun oneLapPerformsAllFourCorners() {
        val run = loop.demo(0)
        run.sample(0, p)
        run.sample(run.durationNanos, q)
        assertEquals(p.x, q.x)
        assertEquals(p.y, q.y)
        for (phase in listOf(ActionPhase.RETRACT, ActionPhase.LAUNCH, ActionPhase.LAND)) {
            val legs = run.legs.filter { it.phase == phase }
            assertEquals(4, legs.size)
            for (leg in legs) {
                if (phase == ActionPhase.RETRACT) {
                    assertEquals(40.0, leg.delta, 1e-6)
                    assertEquals(.08, leg.duration, 1e-6)
                }
                if (phase == ActionPhase.LAUNCH) assertTrue(leg.duration in .18.. .26)
                run.sample(((leg.startTime + leg.duration / 2) * 1e9).roundToLong(), p)
                assertEquals(phase, p.phase)
                assertEquals(.5, p.phaseProgress, 1e-6)
                if (phase == ActionPhase.LAND) assertEquals(3.0, p.heightDp, 1e-6)
            }
        }
    }

    @Test fun releaseUsesTangentThresholdSpeedBoundsAndReducedMotion() {
        for ((v, expected) in listOf(43.0 to 0.0, 52.0 to 700.0, -9000.0 to -1100.0)) {
            val run = loop.release(170.0, 48.0, v, 4000.0, 50.0, false, 0)
            run.sample(0, p)
            assertEquals(expected, p.vx)
            assertEquals(0.0, abs(p.vy))
        }
        val fade = loop.release(170.0, 48.0, 800.0, 0.0, 50.0, true, 0)
        fade.sample(100_000_000, p)
        fade.sample(200_000_000, q)
        assertEquals(.5, p.alpha)
        assertEquals(1.0, q.alpha)
        assertEquals(p.x, q.x)
        assertEquals(0.0, p.velocityDpPerSecond)
    }

    @Test fun captureDuringLaunchResumeAndReverseWithoutJumping() {
        val run = loop.demo(0)
        val jump = run.legs.first { it.phase == ActionPhase.LAUNCH }
        val now = (jump.startTime * 1e9).toLong() + 50_000_000
        run.sample(now, p)
        val caught = run.capture(now)
        assertEquals(ActionPhase.LAUNCH, caught.phase)
        assertEquals(p.vx, caught.vx)
        assertEquals(p.y, caught.y)
        val resumed = run.resume(caught.time, now + 900_000_000)
        resumed.sample(now + 900_000_000, q)
        assertEquals(p.phase, q.phase)
        assertEquals(p.x, q.x)
        assertEquals(p.vy, q.vy)
        val back = run.redirect(now, -p.vx, -p.vy, 5.0)
        back.sample(now, q)
        assertEquals(p.x, q.x, 1e-8)
        assertEquals(p.vx, q.vx, 1e-8)
        back.sample(now + 80_000_000, q)
        assertEquals(0.0, q.velocityDpPerSecond, 1e-5)
        back.sample(now + 100_000_000, q)
        assertTrue(q.velocityDpPerSecond < 0)
    }

    @Test fun resizeProjectsOnceAndRetainsVelocity() {
        val run = loop.fling(0, loop.distanceAt(EdgeLocation(2, .25)), -800.0)
        val newLoop = buildLoop(spec.copy(keyboard = KeyboardDp(400.0)))
        run.sample(10_000_000, p)
        val (projection, next) = run.resize(10_000_000, newLoop)
        next.sample(10_000_000, q)
        assertEquals(p.y, projection.fromY)
        assertEquals(q.y, projection.toY)
        assertTrue(p.y > 400 && q.y <= 376)
        assertEquals(p.edgeFraction, q.edgeFraction, 1e-8)
        assertEquals(p.velocityDpPerSecond, q.velocityDpPerSecond, 1e-8)
        next.sample(11_000_000, p)
        assertTrue(hypot(p.x - q.x, p.y - q.y) <= 1.100001)
    }

    @Test fun arbitraryTimesAreDeterministicAndRollbackOrOverflowLeavesBufferAlone() {
        val run = loop.fling(100, -200.0, 900.0)
        run.sample(15_000_000, p)
        run.sample(Long.MAX_VALUE, q)
        run.sample(15_000_000, q)
        assertEquals(p.x, q.x)
        assertEquals(p.phaseProgress, q.phaseProgress)
        assertFalse(run.sample(99, q))
        assertFalse(loop.fling(Long.MIN_VALUE, 0.0, 900.0).sample(Long.MAX_VALUE, q))
        assertEquals(p.x, q.x)
        assertTrue(loop.fling(Long.MAX_VALUE, 0.0, 900.0).sample(Long.MAX_VALUE, p))
        assertFailsWith<IllegalArgumentException> { loop.fling(0, 0.0, Double.NaN) }
        assertFailsWith<IllegalArgumentException> { loop.nearest(0.0, Double.NaN) }
        assertFailsWith<IllegalArgumentException> { EdgeLocation(0, Double.NaN) }
        assertFailsWith<IllegalArgumentException> { EdgeLocation(4, .5) }
    }
}
