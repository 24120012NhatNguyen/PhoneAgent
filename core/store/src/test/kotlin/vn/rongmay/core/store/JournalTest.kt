package vn.rongmay.core.store

import java.nio.file.Files
import java.nio.file.Path
import java.util.concurrent.CyclicBarrier
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import org.junit.jupiter.api.io.TempDir
import kotlin.test.*
import vn.rongmay.core.contract.*

internal class JournalTest {
    @TempDir lateinit var dir: Path

    @Test fun onlyOneContenderGetsTheEffect() {
        val pool = Executors.newFixedThreadPool(8)
        val barrier = CyclicBarrier(8)
        val calls = AtomicInteger()
        try {
            LocalStore.open(dir).use { store ->
                val futures = List(8) {
                    pool.submit<Outcome> {
                        barrier.await(5, TimeUnit.SECONDS)
                        store.runOnce("same", "id", 1) {
                            calls.incrementAndGet()
                            store.write("state", Block(1, byteArrayOf(42)))
                            Outcome.Cancelled
                        }.outcome
                    }
                }
                val outcomes = futures.map { it.get(10, TimeUnit.SECONDS) }
                assertEquals(1, calls.get())
                assertTrue(Outcome.Cancelled in outcomes)
                assertTrue(outcomes.all { it == Outcome.Cancelled || it == Outcome.Unknown })
            }
        } finally {
            pool.shutdownNow()
        }
    }

    @Test fun damagedJournalNeverAuthorizesReplayOrLeaksText() {
        val marker = "giá-trị-riêng"
        LocalStore.open(dir).use { store ->
            store.runOnce(marker, "task", 1) { Outcome.HandedOff(marker) }
        }
        Files.write(dir.resolve("journal.bin"), marker.encodeToByteArray())
        LocalStore.open(dir).use { store ->
            val failure = assertFailsWith<StoreError.Corrupt> {
                store.runOnce(marker, "task", 1) { fail("Chạy lại") }
            }
            assertNotNull(failure.backup)
            assertFalse(marker in failure.stackTraceToString())
        }
    }

    @Test fun missingMainIsNotAnEmptyJournal() {
        LocalStore.open(dir).use { store ->
            store.runOnce("turn", "task", 1) { Outcome.Cancelled }
        }
        Files.delete(dir.resolve("journal.bin"))
        LocalStore.open(dir).use { store ->
            assertNotNull(assertFailsWith<StoreError.Corrupt> { store.lookup("task") }.backup)
        }
    }

    @Test fun resultTooLongToEncodeLeavesDurableUnknown() {
        LocalStore.open(dir).use { store ->
            val result = store.runOnce("turn", "task", 1) { Outcome.Failed("a".repeat(16_384)) }
            assertEquals(SkillResult("turn", "task", 1, Outcome.Unknown), result)
        }
        LocalStore.open(dir).use { store ->
            assertEquals(Outcome.Unknown, store.runOnce("turn", "task", 1) { fail() }.outcome)
        }
    }
}
