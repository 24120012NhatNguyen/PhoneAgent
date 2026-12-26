package vn.rongmay.core.turn

import java.util.concurrent.*
import kotlin.test.*
import vn.rongmay.core.contract.*

internal class ConcurrencyTest {
    @Test fun expirationDuringApprovalExplainsWhyNothingWasWritten() {
        for (duringPrepare in listOf(false, true)) {
            val f = Fixture()
            f.send()
            f.turn.approve(f.card.turn)
            val expire = { f.clock.instant = TOMORROW.toInstant() }
            if (duringPrepare) f.schedule.prepareHook = expire else expire()
            f.drain()
            assertContains(f.card.text, "Giờ này đã qua")
            assertTrue(f.schedule.attempts.isEmpty())
            assertNotNull(f.card.draft)
            assertNull(f.turn.takeCue())
        }
    }

    @Test fun fatalWriteErrorIsReportedAndStillAllowsReconciliation() {
        val f = Fixture()
        val failure = AssertionError(TITLE)
        f.schedule.effectHook = {
            f.writes.add(f.schedule.attempts.single().second)
            throw failure
        }
        f.send()
        val turn = f.card.turn
        val thrown = runCatching { f.approve() }.exceptionOrNull()
        assertEquals(Stage.UNKNOWN, f.card.stage)
        assertSame(failure, thrown)
        assertFalse(f.card.text.contains(TITLE))
        assertFalse(f.card.busy)
        f.turn.retry(turn)
        f.approve()
        assertEquals(1, f.schedule.attempts.size)
        assertNull(f.turn.takeCue())
        f.schedule.checked = turn.result(success(f.writes.single().at))
        f.turn.checkStatus(turn)
        f.drain()
        assertEquals(Stage.DONE, f.card.stage)
        assertEquals("tie_bell", f.turn.takeCue()?.signal)
    }

    @Test fun reopeningChecksTheLiveScheduleAndDiscardsOldApproval() {
        for (locked in listOf(false, true)) for (approved in listOf(false, true)) {
            for (current in listOf(listOf(SAVED), emptyList(), listOf(SAVED.copy(revision = 9)))) {
                val f = Fixture()
                f.focus(SAVED)
                f.send(SHIFT)
                f.turn.direction(f.card.turn, true)
                val before = f.card
                if (approved) f.turn.approve(before.turn)
                f.turn.environment(READY.copy(locked = locked), locked, emptyList())
                assertEquals(Stage.HIDDEN, f.card.stage)
                f.turn.environment(READY, true, current)
                f.turn.approve(before.turn)
                f.drain()
                assertTrue(f.schedule.attempts.isEmpty())
                assertEquals(before.draft, f.card.draft)
                if (current.singleOrNull() == SAVED) {
                    assertEquals(before.copy(turn = f.card.turn), f.card)
                    f.approve()
                    assertEquals(TOMORROW.plusMinutes(15), f.writes.single().at)
                } else {
                    assertEquals(Stage.ASK, f.card.stage)
                    assertContains(f.card.disabled, Button.APPROVE)
                    f.approve()
                    assertTrue(f.schedule.attempts.isEmpty())
                }
            }
        }
    }

    @Test fun pendingDirectionIsRecheckedWhenReopening() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        assertTrue(f.card.canChangeDirection)
        f.turn.environment(READY, false, emptyList())
        f.focus(SAVED.copy(revision = 9))
        assertFalse(f.card.canChangeDirection)
        assertContains(f.card.text, "đã đổi")
    }

    @Test fun lockCloseAndPermissionChangeBetweenReviewAndWriteKeepDraft() {
        for ((device, open) in listOf(READY.copy(locked = true) to true, READY to false,
            READY.copy(permissions = emptySet()) to true)) {
            val f = Fixture()
            f.send()
            val draft = f.card.draft
            val old = f.card.turn
            f.turn.approve(old)
            f.turn.environment(device, open, emptyList())
            if (device.locked || !open) {
                assertEquals(Stage.HIDDEN, f.card.stage)
                assertFalse(f.card.toString().contains(TITLE))
                assertFalse(f.card.toString().contains(SAMPLE))
                assertTrue(f.card.buttons.isEmpty())
            }
            f.turn.environment(READY, true, emptyList())
            f.turn.approve(old)
            f.drain()
            assertEquals(draft, f.card.draft)
            assertTrue(f.schedule.attempts.isEmpty())
            f.approve()
            assertEquals(Stage.DONE, f.card.stage)
        }
    }

    @Test fun gateRefusesRevokedPermissionAndExpiredTime() {
        val f = Fixture()
        f.send()
        f.turn.environment(READY.copy(permissions = emptySet()), true, emptyList())
        f.approve()
        assertContains(f.card.text, "quyền")
        assertNull(f.turn.takeCue())
        assertTrue(f.schedule.attempts.isEmpty())
        val expired = Fixture()
        expired.send()
        expired.schedule.prepareHook = { expired.clock.instant = TOMORROW.toInstant() }
        expired.approve()
        assertTrue(expired.schedule.attempts.isEmpty())
        assertNotNull(expired.card.draft)
    }

    @Test fun cancellationInterruptsRoutingAndDiscardsLateAnswer() = acrossBarrier { f, pause ->
        f.router.hook = pause
        f.turn.send(SAMPLE)
        return@acrossBarrier { f.turn.cancel(f.card.turn) }
    }

    @Test fun cancellationBeforeEffectAlwaysWins() = acrossBarrier { f, pause ->
        f.schedule.prepareHook = pause
        f.turn.send(SAMPLE)
        awaitDraft(f)
        f.turn.approve(f.card.turn)
        return@acrossBarrier { f.turn.cancel(f.card.turn) }
    }

    private fun awaitDraft(f: Fixture) {
        val limit = System.nanoTime() + TimeUnit.SECONDS.toNanos(4)
        while (f.card.stage == Stage.THINKING && System.nanoTime() < limit) Thread.yield()
        assertEquals(Stage.DRAFT, f.card.stage)
    }

    private fun acrossBarrier(start: (Fixture, () -> Unit) -> (() -> Unit)) {
        val pool = Executors.newSingleThreadExecutor()
        val entered = CountDownLatch(1)
        val interrupted = CountDownLatch(1)
        val caller = Thread.currentThread()
        val f = Fixture(pool)
        try {
            val stop = start(f) {
                if (Thread.currentThread() !== caller) entered.countDown()
                try {
                    CountDownLatch(1).await(5, TimeUnit.SECONDS)
                } catch (_: InterruptedException) {
                    interrupted.countDown() // Mô phỏng bên vẫn cố trả lời sau khi bị ngắt.
                }
            }
            assertTrue(entered.await(4, TimeUnit.SECONDS))
            stop()
            assertTrue(interrupted.await(4, TimeUnit.SECONDS))
            pool.submit {}.get(4, TimeUnit.SECONDS)
            assertEquals(Stage.CANCELLED, f.card.stage)
            assertTrue(f.schedule.attempts.isEmpty())
            assertNull(f.turn.takeCue())
        } finally {
            pool.shutdownNow()
        }
    }

    @Test fun cancelAfterCommitCannotHideRealSuccessOrLeakItWhileLocked() {
        val f = Fixture()
        f.schedule.effectHook = {
            f.turn.cancel(f.card.turn)
            f.turn.environment(READY.copy(locked = true), true, emptyList())
        }
        f.send()
        f.approve()
        assertEquals(Stage.HIDDEN, f.card.stage)
        assertNull(f.card.result)
        assertNull(f.turn.takeCue())
        f.focus()
        assertEquals(Stage.DONE, f.card.stage)
        assertEquals("tie_bell", f.turn.takeCue()?.signal)
    }

    @Test fun postWriteExceptionRequiresLookup() {
        val f = Fixture()
        f.schedule.effectHook = { error(TITLE) }
        f.send()
        f.approve()
        assertEquals(Stage.UNKNOWN, f.card.stage)
        assertFalse(f.card.text.contains(TITLE))
        assertNull(f.turn.takeCue())
    }
}
