package vn.rongmay.core.turn

import java.nio.file.Files
import java.util.concurrent.*
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*
import vn.rongmay.core.store.*

internal class T044ReproTest {
    private val dir = Files.createTempDirectory("t044")
    private val schedule = FakeSchedule()
    private fun open(store: LocalStore, worker: Executor) = ConversationTurn(
        FakeClock(START), FakeRouter(), FakeTime(), schedule, listOf(create, update), READY,
        TOMORROW.plusYears(1).toInstant(), worker, durable = StoreHistory(store))
    private fun await(t: ConversationTurn, vararg s: Stage) {
        val end = System.currentTimeMillis() + 3000
        while ((t.card.stage !in s || t.card.busy) && System.currentTimeMillis() < end) Thread.sleep(5)
    }
    private fun drain(q: FakeQueue) { while (q.tasks.isNotEmpty()) q.step() }
    private fun ask(t: ConversationTurn, q: FakeQueue?, turn: Turn) {
        schedule.checked = turn.result(Outcome.Failed("Chưa có lịch"))
        repeat(3) { t.checkStatus(turn); if (q != null) drain(q) else Thread.sleep(100) }
    }

    private fun hide(interruptible: Boolean) = LocalStore.open(dir).use { store ->
        val pool = Executors.newSingleThreadExecutor()
        try {
            val t = open(store, pool)
            val entered = CountDownLatch(1); val release = CountDownLatch(1)
            schedule.prepareHook = {
                schedule.prepareHook = {}
                entered.countDown()
                if (interruptible) release.await() else while (release.count > 0) Thread.onSpinWait()
            }
            t.send(SAMPLE); await(t, Stage.DRAFT)
            t.approve(t.card.turn); assertTrue(entered.await(3, TimeUnit.SECONDS))
            t.environment(READY, false, emptyList())          // đóng bảng lúc đang chuẩn bị
            release.countDown(); Thread.sleep(200)
            t.environment(READY, true, emptyList())           // mở lại
            t.approve(t.card.turn); await(t, Stage.DONE, Stage.UNKNOWN, Stage.FAILED)
            ask(t, null, t.card.turn)
            assertEquals(0, if (t.card.stage == Stage.DONE) 0 else schedule.writes.size)
            assertNotEquals(Stage.UNKNOWN, t.card.stage, "kẹt, sổ=${store.journalEntries().map { it.revision to it.outcome }}")
        } finally { pool.shutdownNow() }
    }
    @Test fun a1() = hide(true)
    @Test fun a2() = hide(false)

    @Test fun b() {
        LocalStore.open(dir).use { it.runOnce("turn", "task", 1) { Outcome.Failed("Lịch bận") } }
        LocalStore.open(dir).use { store ->
            val q = FakeQueue(); val t = open(store, q)
            val second = Turn("turn", "task", 2)              // app đã lưu bản 2, chết trước dấu bản 2
            t.restore(second); drain(q); ask(t, q, second)
            assertNotEquals(Stage.UNKNOWN, t.card.stage, "kẹt dù lịch nói chưa có")
        }
    }

    @Test fun c() {
        val old = LocalStore.open(dir).use { store ->
            val q = FakeQueue(); val t = open(store, q)
            t.send(SAMPLE); drain(q); val old = t.card.turn
            t.cancel(old); drain(q); old                       // sổ ghi bản 2, app chết khi mới lưu bản 1
        }
        LocalStore.open(dir).use { store ->
            val q = FakeQueue(); val t = open(store, q)
            t.restore(old); drain(q); ask(t, q, old)
            assertNotEquals(Stage.UNKNOWN, t.card.stage, "kẹt, sổ=${store.journalEntries().map { it.revision to it.outcome }}")
        }
    }
}
