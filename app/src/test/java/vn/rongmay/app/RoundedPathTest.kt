package vn.rongmay.app

import kotlin.math.*
import kotlin.test.*

class RoundedPathTest {
    private val path = RoundedPath()
    private val pose = Pose()
    init { path.resize(320f, 720f) }

    @Test fun neverPerchInsideACornerAfterDraggingOrFlinging() {
        for (reduced in listOf(false, true)) {
            for (velocity in listOf(-1050f, 0f, 1050f)) {
                for (y in 0..720 step 5) {
                    path.release(0f, y.toFloat(), 0f, velocity, 50f, reduced, 0)
                    path.sample(3000, pose)
                    assertEquals(Phase.PERCH, pose.phase)
                    val gap = minOf(pose.x, 320f - pose.x, pose.y, 720f - pose.y)
                    assertTrue(gap < .001f, "y=$y velocity=$velocity gap=$gap")
                }
            }
        }
    }

    @Test fun arcThenDecelerateToRestWithoutFrameHistory() {
        path.release(320f, 120f, 0f, -3000f, 50f, false, 100)
        path.sample(100, pose)
        assertEquals(-1100f, pose.vy)
        path.sample(210, pose)
        assertEquals(Phase.CORNER, pose.phase)
        assertTrue(pose.vy < 0 && pose.vx < 0)
        val x = pose.x
        path.sample(7000, pose)
        assertEquals(Phase.PERCH, pose.phase)
        path.sample(210, pose)
        assertEquals(x, pose.x)
    }

    @Test fun allDirectionsStayInsideAndCrossEveryCorner() {
        val edges = mutableSetOf<Edge>()
        for (direction in listOf(-1, 1)) {
            path.release(320f, 240f, 0f, direction * 1000f, 50f, false, 0)
            var x = 320f
            var y = 240f
            for (t in 0L..3000) {
                path.sample(t, pose)
                assertTrue(pose.x in 0f..320f && pose.y in 0f..720f)
                assertTrue(hypot(pose.x - x, pose.y - y) <= 1.101f)
                if (pose.phase == Phase.CORNER) edges.add(pose.edge)
                x = pose.x
                y = pose.y
            }
            assertEquals(Phase.PERCH, pose.phase)
        }
        assertEquals(4, edges.size)
    }

    @Test fun reducedMotionFadesWithoutTraversing() {
        path.release(120f, 200f, 0f, 900f, 50f, true, 0)
        path.sample(50, pose)
        assertEquals(120f, pose.x)
        assertTrue(pose.alpha in 0.01f..0.99f)
        path.sample(200, pose)
        assertEquals(1f, pose.alpha)
        assertEquals(Phase.PERCH, pose.phase)
        assertEquals(0f, pose.vx)
    }

    @Test fun releaseAlongNormalOnlySettles() {
        path.release(11f, 222f, 1200f, 0f, 50f, false, 150)
        path.sample(200, pose)
        assertTrue(pose.x > 0 && pose.x < 11)
        path.sample(500, pose)
        assertEquals(0f, pose.x)
        assertEquals(222f, pose.y, 0.001f)
        assertEquals(Phase.PERCH, pose.phase)
    }
}
