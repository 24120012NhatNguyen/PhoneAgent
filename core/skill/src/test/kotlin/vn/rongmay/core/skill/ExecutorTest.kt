package vn.rongmay.core.skill

import java.util.concurrent.*
import java.util.concurrent.atomic.AtomicInteger
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class ExecutorTest {
    private val play = definition(Risk.PLAY)

    @Test fun recheckJustBeforeDispatch() {
        for (state in listOf(
            ready.copy(locked = true), ready.copy(permissions = setOf("write")),
            ready.copy(revision = 2), ready.copy(capable = false), ready.copy(command = false)
        )) {
            val f = Fixture(play)
            val allow = assertIs<Allow>(f.decide())
            f.state = state
            assertIs<Outcome.Failed>(f.executor.execute(allow).outcome)
            f.state = ready
            assertIs<Outcome.Failed>(f.executor.execute(allow).outcome)
            assertTrue(f.calls.isEmpty())
        }
    }

    @Test fun unknownFailureAndHandOffAreNeverRetried() {
        for (outcome in listOf(Outcome.Unknown, Outcome.HandedOff("Đồng hồ"), Outcome.Failed("Lỗi"))) {
            val f = Fixture(play) {
                if (outcome is Outcome.Failed) error("Nội dung riêng") else outcome
            }
            val allow = assertIs<Allow>(f.decide())
            val result = f.executor.execute(allow)
            if (outcome is Outcome.Failed) {
                assertIs<Outcome.Failed>(result.outcome)
                assertFalse(result.toString().contains("Nội dung riêng"))
            } else assertEquals(outcome, result.outcome)
            assertEquals(result, f.executor.execute(allow))
            assertEquals(result, f.executor.lookup(turn.taskId))
            assertEquals(1, f.calls.size)
        }
    }

    @Test fun concurrentRetriesJoinOneHandler() {
        val pool = Executors.newFixedThreadPool(16)
        val start = CyclicBarrier(16)
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val count = AtomicInteger()
        val f = Fixture(play) {
            count.incrementAndGet()
            entered.countDown()
            check(release.await(5, TimeUnit.SECONDS))
            success
        }
        try {
            val allow = assertIs<Allow>(f.decide())
            val futures = List(16) {
                pool.submit<SkillResult> {
                    start.await(5, TimeUnit.SECONDS)
                    f.executor.execute(allow)
                }
            }
            assertTrue(entered.await(5, TimeUnit.SECONDS))
            assertIs<Outcome.Running>(f.executor.lookup(turn.taskId)?.outcome)
            release.countDown()
            val expected = SkillResult(turn.turnId, turn.taskId, turn.revision, success)
            futures.forEach { assertEquals(expected, it.get(5, TimeUnit.SECONDS)) }
            assertEquals(1, count.get())
            assertIs<Denied>(f.decide(turn.copy(taskId = "different")))
            assertIs<Denied>(f.decide(turn.copy(turnId = "different")))
            assertFalse(f.executor.cancel(turn))
        } finally {
            release.countDown()
            pool.shutdownNow()
        }
    }

    @Test fun cancelBeforeAndDuringExecution() {
        val f = Fixture(play)
        val allow = assertIs<Allow>(f.decide())
        assertTrue(f.executor.cancel(turn))
        assertEquals(Outcome.Cancelled, f.executor.execute(allow).outcome)
        assertTrue(f.calls.isEmpty())
        assertIs<Denied>(f.decide())
        val pool = Executors.newSingleThreadExecutor()
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val running = Fixture(play) {
            entered.countDown()
            check(release.await(5, TimeUnit.SECONDS))
            if (it.cancelled) Outcome.Cancelled else success
        }
        try {
            val permit = assertIs<Allow>(running.decide())
            val result = pool.submit<SkillResult> { running.executor.execute(permit) }
            assertTrue(entered.await(5, TimeUnit.SECONDS))
            assertFalse(running.executor.cancel(turn.copy(revision = 2)))
            assertTrue(running.executor.cancel(turn))
            release.countDown()
            assertEquals(Outcome.Cancelled, result.get(5, TimeUnit.SECONDS).outcome)
            assertEquals(Outcome.Cancelled, running.executor.execute(permit).outcome)
        } finally {
            release.countDown()
            pool.shutdownNow()
        }
    }

    @Test fun cancelRacingEffectHasOneWinner() {
        val worker = Executors.newSingleThreadExecutor()
        try {
            repeat(500) { index ->
                val start = CyclicBarrier(2)
                var writes = 0
                val f = Fixture(play) { execution ->
                    start.await(5, TimeUnit.SECONDS)
                    execution.effect { writes++; success }
                }
                val allow = assertIs<Allow>(f.decide())
                val running = worker.submit<SkillResult> { f.executor.execute(allow) }
                start.await(5, TimeUnit.SECONDS)
                val stopped = f.executor.cancel(turn)
                val result = running.get(5, TimeUnit.SECONDS)
                assertEquals(if (stopped) Outcome.Cancelled else success, result.outcome, "Vòng $index")
                assertEquals(if (stopped) 0 else 1, writes)
                assertEquals(result, f.executor.execute(allow))
            }
        } finally {
            worker.shutdownNow()
        }
    }

    @Test fun cannotPromiseCancellationOnceWriting() {
        lateinit var f: Fixture
        f = Fixture(play) { execution ->
            execution.effect {
                assertEquals(Outcome.Running(canStop = false), f.executor.lookup(turn.taskId)?.outcome)
                assertFalse(f.executor.cancel(turn))
                success
            }
        }
        assertEquals(success, f.executor.execute(assertIs<Allow>(f.decide())).outcome)
    }

    @Test fun deferredWriteChecksStateAfterPreparation() {
        for (state in listOf(ready.copy(locked = true), ready.copy(revision = 2),
            ready.copy(permissions = emptySet()), ready)) {
            var writes = 0
            lateinit var f: Fixture
            f = Fixture(play) { execution ->
                f.state = state
                val result = execution.effect { writes++; success }
                assertIs<Outcome.Failed>(execution.effect { writes++; success })
                result
            }
            val result = f.executor.execute(assertIs<Allow>(f.decide()))
            if (state == ready) assertEquals(success, result.outcome)
            else assertIs<Outcome.Failed>(result.outcome)
            assertEquals(if (state == ready) 1 else 0, writes)
        }
    }

    @Test fun sameRegistryCannotRunTurnTwiceThroughAnotherGate() {
        val f = Fixture(play)
        val other = PolicyGate(f.registry) { _, _ -> ready }
        val a = assertIs<Allow>(f.decide())
        val b = assertIs<Allow>(other.decide(turn, play.call()))
        val result = other.executor.execute(b)
        assertEquals(success, result.outcome)
        assertEquals(Outcome.Failed("Lệnh đã hết hiệu lực"), f.executor.execute(a).outcome)
        assertEquals(result, other.executor.execute(b))
        assertEquals(1, f.calls.size)
    }

    @Test fun unreadableStateBlocksDispatch() {
        val f = Fixture(play)
        var readable = false
        val gate = PolicyGate(f.registry) { _, _ -> if (readable) ready else error("Mất trạng thái") }
        assertIs<Denied>(gate.decide(turn, play.call()))
        readable = true
        val allow = assertIs<Allow>(gate.decide(turn, play.call()))
        readable = false
        assertIs<Outcome.Failed>(gate.executor.execute(allow).outcome)
        assertTrue(f.calls.isEmpty())
    }
}
