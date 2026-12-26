package vn.rongmay.core.store

import java.nio.file.Files
import java.nio.file.Path
import java.time.LocalDate
import java.time.ZoneId
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import org.junit.jupiter.api.io.TempDir
import kotlin.test.*
import vn.rongmay.core.contract.*

internal class StoreTest {
    @TempDir lateinit var dir: Path

    @Test fun checksumCoversVersionPayloadAndLength() {
        val old = "tốt".encodeToByteArray()
        LocalStore.open(dir).use { store ->
            store.write("calendar", Block(3, old))
            store.write("calendar", Block(4, ByteArray(5)))
        }
        val file = dir.resolve("block-calendar.bin")
        val good = Files.readAllBytes(file)
        for (size in 0..good.size) {
            Files.write(file, good.copyOf(size))
            if (size < good.size) checkBackup(old)
        }
        for (i in good.indices) {
            Files.write(file, good.copyOf().apply { this[i] = (this[i].toInt() xor 1).toByte() })
            checkBackup(old)
        }
        Files.write(dir.resolve("block-calendar.bak"), byteArrayOf())
        LocalStore.open(dir).use { store ->
            assertNull(assertFailsWith<StoreError.Corrupt> { store.read("calendar") }.backup)
            assertFailsWith<StoreError.Corrupt> { store.write("calendar", Block(5, old)) }
        }
    }

    private fun checkBackup(old: ByteArray) = LocalStore.open(dir).use { store ->
        val error = assertFailsWith<StoreError.Corrupt> { store.read("calendar") }
        val backup = assertNotNull(error.backup)
        assertEquals(3, backup.version)
        assertContentEquals(old, backup.bytes)
    }

    @Test fun blocksAreIndependentAndDetached() {
        val bytes = byteArrayOf(7)
        LocalStore.open(dir).use { store ->
            store.write("calendar", Block(42, bytes))
            store.write("empty", Block(1, byteArrayOf()))
            bytes[0] = 8
            store.read("calendar")!!.bytes[0] = 9
            assertContentEquals(byteArrayOf(7), store.read("calendar")!!.bytes)
            assertContentEquals(byteArrayOf(), store.read("empty")!!.bytes)
            assertNull(store.read("missing"))
            for (name in listOf("", "../private", "a".repeat(256))) {
                assertFailsWith<IllegalArgumentException> { store.write(name, Block(1, bytes)) }
            }
        }
    }

    @Test fun onlyRememberPinsAndForgetErasesBothCopiesAndResidue() {
        val key = PreferenceKey.text("gym.name")
        val rest = PreferenceKey.int("gym.rest.durationSeconds")
        val source = "thẻ-nghỉ-test"
        val pin = Pin("giá-trị-thử", LocalDate.of(2026, 12, 26), ZoneId.of("Asia/Ho_Chi_Minh"), source)
        val seconds = Pin(90, pin.date, pin.zone, "timer")
        LocalStore.open(dir).use { store ->
            store.remember(key, pin, confirmed = false)
            assertNull(store.recall(key))
            assertFalse(dir.containsBytes(pin.value))
            store.remember(key, pin, confirmed = true)
            store.remember(key, pin.copy(value = "giá-trị-mới"), confirmed = true)
            store.remember(rest, seconds, confirmed = true)
            store.remember(rest, seconds.copy(value = 60), confirmed = false)
            store.write("running", Block(1, byteArrayOf(90)))
        }
        Files.write(dir.resolve("pending.tmp"), pin.value.encodeToByteArray())
        LocalStore.open(dir).use { store ->
            assertFalse(Files.exists(dir.resolve("pending.tmp")))
            assertFailsWith<StoreError.Conflict> { store.recall(PreferenceKey.int("gym.name")) }
            assertEquals(pin.copy(value = "giá-trị-mới"), store.recall(key))
            assertTrue(dir.containsBytes(pin.value))
            assertTrue(dir.containsBytes("giá-trị-mới"))
            // Cũng phải dọn bản ghi dở ngay trong phiên này, trước khi báo đã quên.
            Files.write(dir.resolve("pending.tmp"), pin.value.encodeToByteArray())
            store.forget(key)
            for (value in listOf(pin.value, "giá-trị-mới", source)) assertFalse(dir.containsBytes(value))
            store.forget(key)
        }
        LocalStore.open(dir).use { store ->
            assertNull(store.recall(key))
            assertEquals(seconds, store.recall(rest))
            assertContentEquals(byteArrayOf(90), store.read("running")!!.bytes)
        }
    }

    @Test fun cannotOpenTwiceOrUseAfterClose() {
        val store = LocalStore.open(dir)
        store.use {
            repeat(2) { assertFailsWith<StoreError.Busy> { LocalStore.open(dir.resolve(".")) } }
        }
        LocalStore.open(dir).use {
            store.close()
            assertFailsWith<StoreError.Busy> { LocalStore.open(dir) }
            assertFailsWith<StoreError.Closed> { store.read("test") }
        }
    }

    @Test fun pendingSurvivesEvictionAndRepeatedTextGetsSeparateTurns() {
        val done = Outcome.Succeeded(Evidence.Receipt("cùng câu"), NextAction.VIEW)
        var calls = 0
        LocalStore.open(dir, 3).use { store ->
            assertFails { store.runOnce("a", "1", 1) { error("Dừng giữa chừng") } }
            for (i in 2..5) store.runOnce("b$i", "$i", 2) { calls++; done }
        }
        LocalStore.open(dir, 3).use { store ->
            assertEquals(Outcome.Unknown, store.runOnce("a", "1", 1) { fail() }.outcome)
            assertNull(store.lookup("3"))
            for (i in 4..5) assertEquals(SkillResult("b$i", "$i", 2, done),
                store.runOnce("b$i", "$i", 2) { fail() })
            assertFailsWith<StoreError.Conflict> { store.runOnce("b5", "6", 2) { fail() } }
            assertFailsWith<StoreError.Conflict> { store.runOnce("z", "5", 2) { fail() } }
            assertFailsWith<StoreError.Conflict> { store.runOnce("b5", "5", 3) { fail() } }
        }
        assertEquals(4, calls)
    }

    @Test fun pendingAtCapacityBlocksNewEffectsButNotReaders() {
        val pool = Executors.newFixedThreadPool(5)
        val started = CountDownLatch(1)
        val resume = CountDownLatch(1)
        try {
            LocalStore.open(dir, 1).use { store ->
                val task = pool.submit<SkillResult> {
                    store.runOnce("a", "1", 1) {
                        started.countDown()
                        resume.await(10, TimeUnit.SECONDS)
                        Outcome.Cancelled
                    }
                }
                assertTrue(started.await(5, TimeUnit.SECONDS))
                val readers = List(4) {
                    pool.submit {
                        assertEquals(Outcome.Unknown, store.lookup("1")?.outcome)
                        assertEquals(Outcome.Unknown, store.runOnce("a", "1", 1) { fail() }.outcome)
                        assertFailsWith<StoreError.Full> { store.runOnce("b", "2", 1) { fail() } }
                    }
                }
                readers.forEach { it.get(5, TimeUnit.SECONDS) }
                resume.countDown()
                assertEquals(Outcome.Cancelled, task.get(5, TimeUnit.SECONDS).outcome)
            }
        } finally {
            resume.countDown()
            pool.shutdownNow()
        }
    }
}

internal fun Path.containsBytes(text: String): Boolean = Files.walk(this).use { paths ->
    val needle = text.encodeToByteArray()
    paths.filter { Files.isRegularFile(it) }.anyMatch { path ->
        val data = Files.readAllBytes(path)
        (0..data.size - needle.size).any { i -> needle.indices.all { data[i + it] == needle[it] } }
    }
}
