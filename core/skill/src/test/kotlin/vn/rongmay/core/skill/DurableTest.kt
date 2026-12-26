package vn.rongmay.core.skill

import java.util.concurrent.CancellationException
import kotlin.test.*
import vn.rongmay.core.contract.*

internal class DurableTest {
    @Test fun neitherThrownNorHiddenWriteCanEnableRetry() {
        for (error in listOf(CancellationException(), IllegalArgumentException())) {
            val f = Fixture(definition(Risk.PLAY)) { execution ->
                execution.effect { throw error }
            }
            val result = f.executor.execute(assertIs<Decision.Allow>(f.decide()))
            assertEquals(Outcome.Unknown, result.outcome)
            f.state = ready.copy(revision = 2)
            assertIs<Decision.Denied>(f.decide(turn.copy(revision = 2)))
        }
        val f = Fixture(definition(Risk.PLAY)) { execution ->
            execution.effect { success }
            Outcome.Cancelled
        }
        assertEquals(success, f.executor.execute(assertIs<Decision.Allow>(f.decide())).outcome)
    }

    @Test fun interruptOnlyProvesCancellationBeforeEnteringTheWrite() {
        for (phase in 0..2) {
            val fixture = Fixture(definition(Risk.PLAY)) { execution ->
                if (phase == 0) throw InterruptedException()
                execution.effect {
                    if (phase == 1) throw InterruptedException()
                    success
                }
                throw InterruptedException()
            }
            val expected = listOf(Outcome.Cancelled, Outcome.Unknown, success)[phase]
            try {
                val allow = assertIs<Decision.Allow>(fixture.decide())
                assertEquals(expected, fixture.executor.execute(allow).outcome)
            } finally {
                assertTrue(Thread.interrupted())
            }
        }
    }

    @Test fun storeFailureCompletesWaitersAndFreesTimerOutsideLock() {
        lateinit var registry: SkillRegistry
        val history = object : DurableHistory {
            override fun lookup(taskId: String): SkillResult? {
                assertFalse(Thread.holdsLock(registry))
                return null
            }
            override fun runOnce(turn: Turn, effect: () -> Outcome): SkillResult {
                assertFalse(Thread.holdsLock(registry))
                error("Lỗi kho")
            }
            override fun reconcile(result: SkillResult): SkillResult = fail()
        }
        registry = SkillRegistry(history)
        val timer = definition(Risk.TIMER)
        registry.register(timer) { fail("Chưa có dấu bắt đầu") }
        val gate = PolicyGate(registry) { _, _ -> ready }
        assertNull(gate.executor.lookup(voice.taskId))
        val allow = assertIs<Decision.Allow>(gate.decide(voice, timer.call()))
        repeat(2) { assertEquals(Outcome.Unknown, gate.executor.execute(allow).outcome) }
        assertTrue(registry.history.startingTimers.isEmpty())
        val other = voice.copy(turnId = "other", taskId = "other")
        assertIs<Decision.Allow>(gate.decide(other, timer.call()))
        assertFalse(gate.executor.cancel(other))
    }
}
