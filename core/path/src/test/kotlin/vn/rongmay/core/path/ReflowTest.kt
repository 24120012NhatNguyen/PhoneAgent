package vn.rongmay.core.path

import kotlin.math.*
import kotlin.test.*

class ReflowTest {
    private val spec = screen(400.0, 900.0)
    private val loop = buildLoop(spec)
    private val p = MutableRouteSample()
    private val q = MutableRouteSample()

    @Test fun duplicateInsetsDoNotMoveTheDeadlineOrThePet() {
        for (run in listOf(loop.fling(0, 987.0, 900.0), loop.release(200.0, 450.0, 0.0, 900.0, 50.0, false, 0))) {
            for (time in listOf(20_000_000L, run.durationNanos - 20_000_000L, run.durationNanos)) {
                for (target in listOf(loop, buildLoop(spec))) {
                    val (projection, next) = run.resize(time, target)
                    assertEquals(0L, projection.durationNanos)
                    assertEquals(projection.fromX, projection.toX)
                    assertEquals(projection.fromY, projection.toY)
                    assertSame(run, next)
                }
            }
        }
    }

    @Test fun keyboardDuringFinalBrakingCannotRestartTheRun() {
        val run = loop.fling(0, 987.0, 900.0)
        val time = run.durationNanos - 20_000_000
        val next = run.resize(time, buildLoop(spec.copy(keyboard = KeyboardDp(580.0)))).motion
        assertEquals(run.durationNanos, next.startedAtNanos + next.durationNanos)
        run.sample(time, p)
        next.sample(time, q)
        assertEquals(p.velocityDpPerSecond, q.velocityDpPerSecond, 1e-6)
    }

    @Test fun topSpeedIsAvailableOnTheStraight() {
        val tall = buildLoop(screen(400.0, 2600.0))
        val d = tall.distanceAt(EdgeLocation(1, .1))
        for (speed in listOf(700.0, 900.0, 1100.0)) {
            val run = tall.fling(0, d, speed)
            run.sample(300_000_000, p)
            assertEquals(speed, p.velocityDpPerSecond, 1e-6)
        }
    }

    @Test fun startingNearTheEndOfAFlightDoesNotReplayBothBeatsInPlace() {
        val route = buildLoop(screen(480.0, 800.0, RectDp(205.0, 0.0, 275.0, 52.0)))
        val fly = route.parts.first { it.phase == ActionPhase.FLY }
        val run = route.fling(0, fly.end - 8, 900.0)
        run.sample(200_000_000, p)
        assertNotEquals(ActionPhase.FLY, p.phase)
    }

    @Test fun reverseInFlightDescendsFromTheActualHeight() {
        val route = buildLoop(screen(480.0, 800.0, RectDp(205.0, 0.0, 275.0, 52.0)))
        val m = route.demo(0)
        val fly = m.legs.single { it.phase == ActionPhase.FLY }
        val t = ((fly.startTime + fly.duration / 2) * 1e9).roundToLong()
        m.sample(t, p)
        val next = m.redirect(t, -p.vx, -p.vy, 50.0)
        assertEquals(16.0, p.heightDp, 1e-6)
        next.sample(t, q)
        assertEquals(p.heightDp, q.heightDp, 1e-6)
        assertEquals(p.phase, q.phase)
        next.sample(t + 40_000_000, q)
        assertTrue(q.heightDp > 0 && q.heightDp < p.heightDp)
        next.sample(t + 80_000_000, q)
        assertEquals(0.0, q.heightDp, 1e-6)
    }
}
