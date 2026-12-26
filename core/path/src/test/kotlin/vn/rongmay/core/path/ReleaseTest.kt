package vn.rongmay.core.path

import kotlin.math.*
import kotlin.test.*

class ReleaseTest {
    private val p = MutableRouteSample()

    @Test fun dockFromInteriorIsContinuous() {
        val loop = buildLoop(screen())
        val run = loop.release(140.0, 382.0, 0.0, 6.0, 50.0, false, 0)
        run.sample(0L, p)
        assertEquals(140.0, p.x)
        assertEquals(382.0, p.y)
        assertTrue(run.durationNanos > 0L)
        for (time in 0..run.durationNanos step 1_000_000L) {
            val x = p.x
            val y = p.y
            run.sample(time, p)
            assertTrue(hypot(x - p.x, y - p.y) <= 1.100001)
            assertEquals(382.0, p.y)
        }
        run.sample(run.durationNanos, p)
        assertEquals(40.0, p.x)
        assertEquals(0.0, p.vx)
    }

    @Test fun noDockThroughFloatingKeyboard() {
        val ime = RectDp(175.0, 100.0, 225.0, 130.0)
        val loop = buildLoop(screen().copy(keyboard = KeyboardDp(ime.top, ime)))
        val run = loop.release(200.0, 174.0, 0.0, 0.0, 50.0, false, 0)
        for (time in 0..run.durationNanos step 1_000_000L) {
            run.sample(time, p)
            if (time == 0L) assertEquals(ActionPhase.FADE, p.phase)
            assertFalse(p.x in 151.0..249.0 && p.y in 76.0..154.0)
        }
    }

    @Test fun nearestIsExactOnBothConcaveAndConvexArcs() {
        val loop = buildLoop(screen(490.0, 800.0, RectDp(200.0, 0.0, 290.0, 56.0)))
        for (part in loop.parts) {
            loop.sampleAt(part.start + part.length * .65, p)
            val d = loop.nearest(p.x + 2*p.inwardX, p.y + 2*p.inwardY)
            assertEquals(part.start + part.length * .65, d, 1e-6)
        }
    }
}
