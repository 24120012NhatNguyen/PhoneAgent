package vn.rongmay.app

import kotlin.test.*

class PetMotionTest {
    private val path = RoundedPath()
    private val motion = PetMotion(path, 8f, 50f, 500L)

    init { motion.resize(320f, 720f, 0) }

    @Test fun downFreezesAtEventTimeEvenBetweenFrames() {
        motion.down(300f, 500f, 0)
        motion.move(300f, 420f, 80)
        motion.up(300f, 400f, 100)
        val expected = Pose()
        path.sample(283, expected)
        assertTrue(expected.vy < -700f)
        motion.tick(250)
        assertNotEquals(expected.y, motion.pose.y)
        motion.down(300f, 240f, 283)
        assertEquals(expected.y, motion.pose.y)
        assertEquals(expected.vy, motion.caught.vy)
        assertEquals(expected.phase, motion.caught.phase)
        motion.move(303f, 241f, 300)
        motion.tick(3000)
        assertEquals(expected.y, motion.pose.y)
        assertEquals(0f, motion.pose.vy)
        assertEquals(Gesture.HOLD, motion.up(303f, 241f, 3010))
    }

    @Test fun slopIsStrictAndTapDoesNotThrow() {
        motion.down(10f, 20f, 0)
        motion.move(18f, 20f, 20)
        assertEquals(Gesture.TAP, motion.up(18f, 20f, 80))
        motion.tick(200)
        assertEquals(320f, motion.pose.x)
    }

    @Test fun cancelAndDuplicateUpNeverTap() {
        motion.down(20f, 50f, 0)
        motion.move(0f, 90f, 10)
        assertEquals(300f, motion.pose.x)
        motion.cancel(20)
        assertEquals(Gesture.NONE, motion.up(0f, 90f, 40))
        motion.tick(500)
        assertEquals(320f, motion.pose.x)
        assertEquals(Phase.PERCH, motion.pose.phase)
    }

    @Test fun resizeKeepsEdgeAndFractionAndPausedReleaseDoesNotFling() {
        motion.down(0f, 0f, 0)
        motion.move(-400f, -100f, 50)
        motion.up(-400f, -100f, 300)
        motion.tick(650)
        assertEquals(Phase.PERCH, motion.pose.phase)
        val y = motion.pose.y
        motion.resize(720f, 320f, 700)
        assertEquals(0f, motion.pose.x)
        assertEquals(y * 320f / 720f, motion.pose.y, 0.001f)
    }

    @Test fun resizeWhileDraggingKeepsTheFingerHold() {
        motion.down(320f, 450f, 0)
        motion.move(120f, 450f, 30)
        val x = motion.pose.x * 720f / 320f
        val y = motion.pose.y * 320f / 720f
        motion.resize(720f, 320f, 40)
        motion.tick(2000)
        assertEquals(Phase.DRAG, motion.pose.phase)
        assertEquals(x, motion.pose.x, .001f)
        assertEquals(y, motion.pose.y, .001f)
        // Ngón ở tọa độ mới: mẫu đầu không làm thú nhảy, mẫu sau kéo tiếp.
        motion.move(600f, 100f, 2010)
        assertEquals(x, motion.pose.x, .001f)
        motion.move(590f, 120f, 2030)
        assertEquals(x - 10f, motion.pose.x, .001f)
        assertEquals(y + 20f, motion.pose.y, .001f)
        assertEquals(Gesture.DRAG, motion.up(590f, 120f, 2400))
    }

    @Test fun resizeWhileHoldingStillTapsAndNeverFlingsAcrossFrames() {
        motion.down(320f, 450f, 0)
        motion.resize(720f, 320f, 40)
        assertTrue(motion.pressed)
        assertEquals(Gesture.TAP, motion.up(100f, 90f, 60))
        motion.down(100f, 90f, 100)
        motion.move(60f, 90f, 130)
        motion.resize(320f, 720f, 140)
        motion.up(10f, 600f, 150)
        assertNotEquals(Phase.RUN, motion.pose.phase)
    }

    @Test fun denseBatchesStillFlingAndDoNotWrapTime() {
        motion.down(120f, 300f, 0)
        repeat(1000) { motion.move(120f, 300f - it / 10f, it / 10L) }
        motion.up(120f, 200f, 100)
        assertEquals(Phase.RUN, motion.pose.phase)
        assertTrue(motion.pose.vy <= -700f)
    }

    @Test fun interruptDockBeforeSlop() {
        motion.down(300f, 400f, 0)
        motion.move(250f, 400f, 30)
        motion.cancel(50)
        motion.down(285f, 400f, 95)
        assertEquals(Phase.DOCK, motion.caught.phase)
        val x = motion.caught.x
        motion.tick(700)
        assertEquals(x, motion.pose.x)
        motion.cancel(800)
        motion.tick(1000)
        assertEquals(320f, motion.pose.x)
    }

    @Test fun pauseCancelsFlightAndKeepsPositionUntilWake() {
        motion.down(300f, 500f, 0)
        motion.up(300f, 400f, 90)
        motion.pause(150)
        val y = motion.pose.y
        motion.tick(60000)
        assertEquals(y, motion.pose.y, .001f)
        assertEquals(Phase.PERCH, motion.pose.phase)
    }
}
