package vn.rongmay.app

import kotlin.test.*

class PetSessionTest {
    private val session = PetSession()

    @Test fun unlockBeforeKeyguardCatchesUpRestoresWithoutAnotherBroadcast() {
        session.start()
        assertTrue(session.shouldShow(0, true, true))
        assertFalse(session.shouldShow(100, false, false))
        assertNull(session.nextCheck(100, false, false, false)) // SCREEN_OFF
        assertEquals(1500L, session.nextCheck(500, true, false, false, screenOn = true))
        assertFalse(session.shouldShow(700, false, false))
        val delay = assertNotNull(session.nextCheck(700, true, false, true)) // USER_PRESENT
        assertTrue(delay in 1..1000L)
        assertTrue(session.shouldShow(700 + delay, true, true))
    }

    @Test fun earlyUserPresentDoesNotDiscardWakeCheckOrChangePosition() {
        val motion = PetMotion(RoundedPath(), 8f, 50f, 500)
        motion.resize(320f, 720f, 0)
        motion.down(320f, 450f, 10)
        motion.move(0f, 350f, 60)
        motion.up(0f, 350f, 300)
        motion.tick(500)
        val x = motion.pose.x
        val y = motion.pose.y
        assertEquals(Edge.LEFT, motion.pose.edge)
        session.start()
        motion.pause(600)
        assertNull(session.nextCheck(600, false, false, false))
        assertEquals(1500L, session.nextCheck(1000, true, false, false, screenOn = true))
        assertEquals(500L, session.nextCheck(1100, true, false, true))
        assertFalse(session.shouldShow(1600, false, false))
        assertEquals(900L, session.nextCheck(1600, true, false, false))
        assertEquals(500L, session.nextCheck(2000, true, false, false)) // AppOps
        assertTrue(session.shouldShow(2500, true, true))
        motion.tick(2500)
        assertEquals(x, motion.pose.x)
        assertEquals(y, motion.pose.y)
        assertEquals(Phase.PERCH, motion.pose.phase)
    }

    @Test fun lockedScreenHasNoRecurringChecksAndOffCancelsPendingCheck() {
        session.start()
        assertEquals(1500L, session.nextCheck(0, true, false, false, screenOn = true))
        assertEquals(500L, session.nextCheck(1000, true, false, false))
        assertNull(session.nextCheck(1500, true, false, false))
        assertEquals(500L, session.nextCheck(5000, true, false, true))
        assertNull(session.nextCheck(5500, true, false, false))
        assertNotNull(session.nextCheck(6000, true, false, true))
        assertNull(session.nextCheck(6100, false, false, false))
        assertNull(session.nextCheck(6200, true, false, false))
        session.stop()
        assertNull(session.nextCheck(6300, true, false, true))
    }

    @Test fun onlyExplicitStartCanShowAndStopSurvivesWake() {
        assertFalse(session.shouldShow(0, true, true))
        session.start()
        assertTrue(session.shouldShow(0, true, true))
        assertFalse(session.shouldShow(200, false, true))
        assertFalse(session.shouldShow(300, true, false))
        assertTrue(session.shouldShow(400, true, true))
        session.stop()
        assertFalse(session.shouldShow(500, true, true))
    }

    @Test fun timeoutCountsSleepingTimeAndCannotResurrect() {
        session.start()
        session.hide(200)
        assertFalse(session.shouldShow(1800199, true, true))
        assertFalse(session.shouldShow(1800200, false, true))
        assertTrue(session.shouldShow(1800200, true, true))
        session.hide(2000000)
        session.stop()
        assertFalse(session.shouldShow(4000000, true, true))
    }

    @Test fun revokeEvenWhileHiddenEndsSession() {
        session.start()
        session.hide(1000)
        assertFalse(session.shouldShow(2000, true, true, granted = false))
        assertFalse(session.shouldShow(2000000, true, true))
    }
}
