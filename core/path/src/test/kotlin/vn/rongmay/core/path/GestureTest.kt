package vn.rongmay.core.path

import kotlin.test.*

class GestureTest {
    @Test fun touchStaysInsideDrawAndAwayFromBothBackStrips() {
        val route = buildLoop(screen(400.0, 800.0, RectDp(0.0, 350.0, 34.0, 450.0)))
        val bounds = FrameBounds()
        val p = MutableRouteSample()
        repeat(2000) {
            route.sampleAt(route.totalLengthDp * it / 2000, p)
            route.bounds(p, bounds)
            val d = bounds.draw
            with(bounds.touch) {
                assertTrue(left >= d.left && top >= d.top && right <= d.right && bottom <= d.bottom)
                assertTrue(left >= 16.0 && right <= 384.0 && top >= 24.0 && bottom <= 772.0)
                val inward = (left + right - 2 * p.x) * p.inwardX + (top + bottom - 2 * p.y) * p.inwardY
                assertTrue(inward > 0)
            }
        }
    }

    @Test fun exclusionUsesUnionAndClipsTheActualRequestPerEdge() {
        val loop = buildLoop(screen())
        val requests = listOf(RectDp(0.0, 20.0, 70.0, 160.0), RectDp(30.0, 80.0, 80.0, 180.0),
            RectDp(300.0, 310.0, 332.0, 450.0))
        for (edge in 0..3) {
            assertEquals(0.0, loop.exclusions(edge, emptyList()).totalDp)
            val plan = loop.exclusions(edge, requests.reversed())
            assertEquals(if (edge % 2 == 0) 112.0 else 200.0, plan.totalDp)
            assertEquals(plan.totalDp, plan.intervals.sumOf { it.endInclusive - it.start })
        }
    }
}
