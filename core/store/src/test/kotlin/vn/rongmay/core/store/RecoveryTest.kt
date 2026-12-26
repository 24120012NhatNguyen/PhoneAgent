package vn.rongmay.core.store

import java.nio.file.Files
import java.nio.file.Path
import org.junit.jupiter.api.io.TempDir
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Turn

internal class RecoveryTest {
    @TempDir lateinit var dir: Path
    private val saved = Outcome.Succeeded(Evidence.Receipt("ok"), NextAction.VIEW)
    private val failure = Outcome.Failed("Chưa ghi")
    private val pending = SkillResult("turn", "task", 1, Outcome.Unknown)

    @Test fun onlyProofOfNoEffectLetsNewerRevisionRun() {
        val retryable = listOf(failure, Outcome.Cancelled, Outcome.NeedsInput("Giờ?", "Nháp"),
            Outcome.NeedsConsent("Đồng ý?", "Nháp"))
        val blocked = listOf(saved, Outcome.HandedOff("Lịch"), Outcome.Unknown, Outcome.Running(true))
        (retryable + blocked).forEachIndexed { i, outcome ->
            val path = dir.resolve("$i")
            LocalStore.open(path).use { it.runOnce("turn", "task", 2) { outcome } }
            LocalStore.open(path).use { store ->
                assertEquals(outcome, store.runOnce("turn", "task", 2) { fail() }.outcome)
                for (revision in listOf(1L, 3L)) {
                    if (revision == 3L && outcome in retryable) {
                        assertEquals(saved, store.runOnce("turn", "task", revision) { saved }.outcome)
                    } else assertFailsWith<StoreError.Conflict> {
                        store.runOnce("turn", "task", revision) { fail() }
                    }
                }
                assertFailsWith<StoreError.Conflict> { store.runOnce("other", "task", 4) { fail() } }
                assertFailsWith<StoreError.Conflict> { store.runOnce("turn", "other", 4) { fail() } }
            }
        }
    }

    @Test fun cannotResolveDuringEffectOrWithStaleEvidence() {
        val receipt = pending.copy(outcome = saved)
        LocalStore.open(dir, 1).use { store ->
            store.runOnce("turn", "task", 1) {
                assertFailsWith<StoreError.Busy> { store.reconcile(pending.copy(outcome = failure)) }
                assertFailsWith<StoreError.Busy> { store.close() }
                Outcome.Running(false)
            }
            assertFailsWith<StoreError.Full> { store.runOnce("b", "c", 1) { fail() } }
            for (wrong in listOf(receipt.copy(turnId = "x"), receipt.copy(taskId = "x"), receipt.copy(revision = 2)))
                assertFailsWith<StoreError.Conflict> { store.reconcile(wrong) }
            assertEquals(receipt, store.reconcile(receipt))
            assertFailsWith<StoreError.Conflict> { store.reconcile(pending.copy(outcome = failure)) }
        }
        LocalStore.open(dir, 1).use { store ->
            assertEquals(listOf(receipt), store.journalEntries())
            assertEquals(saved, store.runOnce("b", "c", 1) { saved }.outcome)
        }
    }

    @Test fun interruptedCancellationIsSavedAndUnencodableResultStaysUnknown() {
        for (i in 0..1) {
            LocalStore.open(dir.resolve("$i")).use { store ->
                val expected = if (i == 0) pending.copy(outcome = Outcome.Cancelled) else pending
                try {
                    assertEquals(expected, store.runOnce("turn", "task", 1) {
                        if (i == 0) Thread.currentThread().interrupt()
                        if (i == 0) Outcome.Cancelled else Outcome.Failed("\uD83D")
                    })
                } finally {
                    assertEquals(i == 0, Thread.interrupted())
                }
                assertEquals(expected, store.lookup("task"))
                if (i == 0) assertFailsWith<StoreError.Conflict> { store.reconcile(pending.copy(outcome = saved)) }
                else assertEquals(saved, store.reconcile(pending.copy(outcome = saved)).outcome)
            }
        }
    }

    @Test fun staleBackupWithRetryableResultCannotHideNewerAttempt() {
        val newer = pending.copy(revision = 2)
        LocalStore.open(dir).use { store ->
            store.runOnce("turn", "task", 1) { failure }
            store.runOnce("turn", "task", 2) { Outcome.Unknown }
            Files.write(dir.resolve("journal.bin"), byteArrayOf(1))
            store.recoverJournal(Recovery.BACKUP)
            assertEquals(newer, StoreHistory(store).lookup(Turn("turn", "task", 1)))
            assertEquals(newer, store.runOnce("turn", "task", 2) { fail() })
            assertFailsWith<StoreError.Conflict> { store.reconcile(pending.copy(outcome = failure)) }
            assertFailsWith<StoreError.Conflict> { store.runOnce("turn", "task", 3) { fail() } }
            store.reconcile(newer.copy(outcome = failure))
            assertEquals(saved, store.runOnce("turn", "task", 3) { saved }.outcome)
        }
    }

    @Test fun evictedIdsCannotBeRecombinedWithNewIds() {
        LocalStore.open(dir, 1).use { store ->
            store.runOnce("turn", "task", 1) { saved }
            store.runOnce("other", "another", 1) { saved }
            assertNull(store.lookup("task"))
            assertFailsWith<StoreError.Conflict> { store.runOnce("turn", "fresh", 1) { fail() } }
            assertFailsWith<StoreError.Conflict> { store.runOnce("fresh", "task", 1) { fail() } }
        }
    }

    @Test fun damagedJournalAndBlockRequireDeliberateRecoveryAndKeepOriginalBytes() {
        val damage = "hỏng thử"
        LocalStore.open(dir).use { store ->
            store.runOnce("turn", "task", 1) { saved }
            assertFailsWith<StoreError.Conflict> { store.recoverJournal(Recovery.START_OVER) }
            Files.writeString(dir.resolve("journal.bin"), damage)
            assertFailsWith<StoreError.Corrupt> { store.lookup("task") }
            store.recoverJournal(Recovery.BACKUP)
            assertEquals(pending, store.lookup("task"))
            assertEquals(pending, store.runOnce("turn", "task", 1) { fail() })
            assertTrue(dir.containsBytes(damage))
            store.write("reminders", Block(3, byteArrayOf(1)))
            Files.writeString(dir.resolve("block-reminders.bin"), "vỡ")
            store.recoverBlock("reminders", Recovery.BACKUP)
            assertEquals(3, store.read("reminders")?.version)
            assertTrue(dir.containsBytes("vỡ"))
            Files.writeString(dir.resolve("journal.bin"), "hỏng lần hai")
            Files.writeString(dir.resolve("journal.bak"), "hỏng dự phòng")
            assertFailsWith<StoreError.Corrupt> { store.recoverJournal(Recovery.BACKUP) }
            store.recoverJournal(Recovery.START_OVER)
            assertTrue(dir.containsBytes("hỏng lần hai"))
            assertTrue(dir.containsBytes("hỏng dự phòng"))
            assertEquals(saved, store.runOnce("new", "new", 1) { saved }.outcome)
        }
    }
}
