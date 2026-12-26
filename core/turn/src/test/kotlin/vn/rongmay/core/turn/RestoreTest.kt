package vn.rongmay.core.turn

import java.nio.file.Path
import org.junit.jupiter.api.io.TempDir
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*
import vn.rongmay.core.store.*

internal class RestoreTest {
    @TempDir lateinit var dir: Path
    private val schedule = FakeSchedule()
    private val queue = FakeQueue()
    private fun open(store: LocalStore) = ConversationTurn(
        FakeClock(START), FakeRouter(), FakeTime(), schedule, listOf(create, update), READY,
        TOMORROW.plusYears(1).toInstant(), queue, durable = StoreHistory(store)
    )
    private fun drain() { while (queue.tasks.isNotEmpty()) queue.step() }

    private fun first(answer: Outcome): Card = LocalStore.open(dir).use { store ->
        val turn = open(store)
        schedule.answer = answer
        turn.send(SAMPLE)
        drain()
        turn.approve(turn.card.turn)
        drain()
        turn.card
    }

    @Test fun reloadSuccessWithoutReplayingEffectOrCelebration() {
        val done = first(success(TOMORROW))
        assertEquals(Stage.DONE, done.stage)
        LocalStore.open(dir).use { store ->
            val restored = open(store)
            restored.restore(done.turn)
            restored.environment(READY.copy(locked = true), true, emptyList())
            drain()
            assertEquals(Stage.HIDDEN, restored.card.stage)
            assertNull(restored.card.result)
            restored.environment(READY, true, emptyList())
            assertEquals(done.text, restored.card.text)
            assertEquals(done.result, restored.card.result)
            restored.approve(done.turn)
            drain()
            assertNull(restored.takeCue())
            assertEquals(1, schedule.attempts.size)
        }
    }

    @Test fun mismatchedTimeOrReceiptMustNotUnlockRetryOrPersistSuccess() {
        val pending = first(success(TOMORROW.plusDays(1)))
        LocalStore.open(dir).use { store ->
            val restored = open(store)
            restored.restore(pending.turn, pending.draft)
            drain()
            for (wrong in listOf(pending.turn.result(success(TOMORROW.plusDays(1))),
                pending.turn.copy(revision = 2).result(Outcome.Failed("Chưa có")))) {
                schedule.checked = wrong
                restored.checkStatus(pending.turn)
                drain()
                restored.retry(pending.turn)
                restored.approve(pending.turn)
                drain()
                assertEquals(Stage.UNKNOWN, restored.card.stage)
                assertContains(restored.card.disabled, Button.RETRY)
                assertEquals(Outcome.Unknown, store.lookup(pending.turn.taskId)?.outcome)
            }
            schedule.checked = pending.turn.result(success(TOMORROW))
            restored.checkStatus(pending.turn)
            drain()
            assertEquals(Stage.DONE, restored.card.stage)
            assertEquals(schedule.checked, store.lookup(pending.turn.taskId))
            assertEquals(1, schedule.attempts.size)
        }
    }

    @Test fun reconcileAbsenceReopenEditAndApproveUnderSameIds() {
        val pending = first(Outcome.Unknown)
        val original = pending.turn
        LocalStore.open(dir).use { store ->
            val restored = open(store)
            restored.restore(original, pending.draft)
            drain()
            schedule.checked = original.result(Outcome.Failed("Chưa có lịch"))
            restored.checkStatus(original)
            drain()
            assertEquals(Stage.FAILED, restored.card.stage)
        }
        LocalStore.open(dir).use { store ->
            val restored = open(store)
            restored.restore(original, pending.draft)
            drain()
            restored.edit(original, SAMPLE)
            drain()
            val next = original.copy(revision = 2)
            assertEquals(next, restored.card.turn)
            schedule.answer = null
            restored.approve(next)
            drain()
            assertEquals(Stage.DONE, restored.card.stage)
            assertEquals(1, schedule.writes.size)
            assertEquals(next.result(success(TOMORROW)), store.lookup(original.taskId))
        }
    }

    @Test fun absenceBeforeFirstMarkerStillRequiresAuthoritativeLookup() {
        val expected = Turn("turn", "task", 1)
        LocalStore.open(dir).use { store ->
            val restored = open(store)
            restored.restore(expected)
            drain()
            assertEquals(Stage.UNKNOWN, restored.card.stage)
            schedule.checked = expected.result(Outcome.Failed("Chưa đặt"))
            restored.checkStatus(expected)
            drain()
            assertEquals(Stage.FAILED, restored.card.stage)
            assertEquals(schedule.checked, store.lookup(expected.taskId))
            restored.retry(expected)
            assertEquals(Stage.ASK, restored.card.stage)
        }
    }

    @Test fun differentRevisionNeverUsesTheOldDraftOrChecksTheWrongWrite() {
        val old = Turn("turn", "task", 1)
        val newer = old.copy(revision = 3)
        val draft = Fixture().apply { send() }.card.draft!!
        val receipt = success(TOMORROW.plusMinutes(15))
        for ((held, marked) in listOf(old to newer, newer to old)) {
            LocalStore.open(dir.resolve("held-${held.revision}")).use { store ->
                store.runOnce(marked.turnId, marked.taskId, marked.revision) { Outcome.Unknown }
                val restored = open(store)
                restored.restore(held, draft)
                drain()
                assertEquals(marked, restored.card.turn)
                assertNull(restored.card.draft)
                schedule.checked = held.result(Outcome.Failed("Chưa ghi"))
                restored.checkStatus(held)
                drain()
                assertEquals(Stage.UNKNOWN, restored.card.stage)
                schedule.checked = marked.result(receipt)
                restored.checkStatus(marked)
                drain()
                assertEquals(Stage.DONE, restored.card.stage)
                assertEquals(marked.result(receipt), store.lookup(held.taskId))
            }
        }
    }

    @Test fun journalAdvancesWhileWaitingForLookup() {
        LocalStore.open(dir).use { store ->
            val old = Turn("turn", "task", 1)
            val restored = open(store)
            restored.restore(old)
            drain()
            schedule.checked = old.result(Outcome.Failed("Chưa có"))
            restored.checkStatus(old)
            val current = store.runOnce(old.turnId, old.taskId, 2) { success(TOMORROW) }
            drain()
            assertEquals(current, restored.card.result)
            assertEquals(Stage.DONE, restored.card.stage)
            assertNull(restored.takeCue())
        }
    }

    @Test fun cancellationBeforeDispatchSurvivesRestartAndInvalidatesOldRevision() {
        val cancelled = LocalStore.open(dir).use { store ->
            val turn = open(store)
            turn.send(SAMPLE)
            drain()
            val draft = turn.card
            turn.approve(draft.turn)
            turn.cancel(draft.turn)
            drain()
            assertEquals(Stage.CANCELLED, turn.card.stage)
            assertFailsWith<StoreError.Conflict> {
                store.runOnce(draft.turn.turnId, draft.turn.taskId, draft.turn.revision) { fail() }
            }
            turn.card.turn
        }
        LocalStore.open(dir).use { store ->
            val restored = open(store)
            restored.restore(cancelled)
            drain()
            assertEquals(Stage.CANCELLED, restored.card.stage)
            assertTrue(schedule.attempts.isEmpty())
        }
    }

    @Test fun cancelDuringPrepareCanStillResolveTheInterruptedRevision() {
        LocalStore.open(dir).use { store ->
            val turn = open(store)
            turn.send(SAMPLE)
            drain()
            val expected = turn.card.turn
            schedule.prepareHook = {
                turn.cancel(expected)
                assertTrue(Thread.interrupted())
                // Chạy việc hủy khi luồng chuẩn bị chưa trả về.
                val worker = Thread { queue.step() }
                worker.start()
                worker.join(5000)
                assertFalse(worker.isAlive)
                Thread.currentThread().interrupt()
            }
            turn.approve(expected)
            try {
                drain()
            } finally {
                Thread.interrupted()
            }
            assertEquals(expected, turn.card.turn)
            assertEquals(Stage.UNKNOWN, turn.card.stage)
            assertTrue(schedule.attempts.isEmpty())
            schedule.checked = expected.result(Outcome.Cancelled)
            turn.checkStatus(expected)
            drain()
            assertEquals(Stage.CANCELLED, turn.card.stage)
            assertEquals(schedule.checked, store.lookup(expected.taskId))
        }
    }
}
