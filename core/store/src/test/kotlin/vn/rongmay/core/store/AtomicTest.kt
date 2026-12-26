package vn.rongmay.core.store

import java.io.FileOutputStream
import java.io.IOException
import java.nio.file.Files
import java.nio.file.Path
import java.time.LocalDate
import java.time.ZoneId
import org.junit.jupiter.api.io.TempDir
import kotlin.test.*
import vn.rongmay.core.contract.*

internal class AtomicTest {
    @TempDir lateinit var root: Path

    private val install = listOf(Step.CREATE, null, Step.SYNC_FILE, Step.CLOSE, Step.MOVE, Step.SYNC_DIR)
    private val save = install + install

    @Test fun oldOrNewAtEveryBoundaryAndEveryPrefix() {
        val old = Block(1, byteArrayOf(0, 1, -1))
        val new = Block(2, ByteArray(41) { it.toByte() })
        for (previous in listOf(null, old)) {
            interruptEach(
                setup = { if (previous != null) write("reminders", previous) },
                change = { _, _ -> write("reminders", new) },
                verify = {
                    val found = read("reminders")
                    val expected = if (found?.version == 2) new else previous
                    assertEquals(expected?.version, found?.version)
                    assertContentEquals(expected?.bytes, found?.bytes)
                }
            )
        }
    }

    @Test fun interruptedPinAndForgetPreserveOtherKeys() {
        val key = PreferenceKey.text("gym.name")
        val other = PreferenceKey.int("gym.rest.durationSeconds")
        val pin = Pin("nội-dung-cũ", LocalDate.of(2026, 12, 26), ZoneId.of("UTC"), "nguồn-thử")
        val newer = pin.copy(value = "nội-dung-mới")
        val rest = Pin(90, pin.date, pin.zone, "timer")
        val deletion = listOf(Step.DELETE, Step.SYNC_DIR)
        for (forgetting in listOf(false, true)) {
            interruptEach(
                expected = if (forgetting) deletion + deletion + deletion else save,
                setup = {
                    remember(other, rest, true)
                    remember(key, pin, true)
                },
                change = { dir, _ ->
                    if (forgetting) {
                        Files.write(dir.resolve("pending.tmp"), pin.value.encodeToByteArray())
                        forget(key)
                    } else remember(key, newer, true)
                },
                verify = { dir ->
                    assertEquals(rest, recall(other))
                    val current = recall(key)
                    assertTrue(current == pin || current == (if (forgetting) null else newer))
                    if (current == null) {
                        assertFalse(dir.containsBytes(pin.value))
                        assertFalse(dir.containsBytes(pin.source))
                    }
                }
            )
        }
    }

    @Test fun interruptedJournalNeverRepeatsAnEffect() {
        val result = SkillResult("turn", "task", 2, Outcome.HandedOff("lịch"))
        var calls = 0
        interruptEach(
            expected = save + save + save + save,
            resultWrite = 3 * save.size,
            setup = { calls = 0 },
            change = { _, resultFault ->
                val actual = runOnce("turn", "task", 2) { calls++; result.outcome }
                if (resultFault) assertEquals(result.copy(outcome = Outcome.Unknown), actual)
                else assertEquals(result, actual)
            },
            verify = {
                val seen = lookup("task")
                if (seen == result) assertEquals(1, calls)
                if (calls == 1) assertNotNull(seen)
                if (seen != null) {
                    assertTrue(seen == result || seen == result.copy(outcome = Outcome.Unknown))
                    assertEquals(seen, runOnce("turn", "task", 2) { fail("Lặp tác dụng") })
                }
            }
        )
    }

    // Chạy lần đầu lấy dấu vết thực. Mỗi lần sau chỉ cắt ở đúng một điểm.
    private fun interruptEach(
        expected: List<Step?> = save,
        resultWrite: Int = Int.MAX_VALUE,
        setup: LocalStore.() -> Unit,
        change: LocalStore.(Path, Boolean) -> Unit,
        verify: LocalStore.(Path) -> Unit
    ) {
        val trace = mutableListOf<Step?>()
        val steps = mutableListOf<Int>()
        fun attempt(cut: Int, prefix: Int = -1) {
            var index = 0
            val dir = Files.createTempDirectory(root, "run")
            LocalStore.open(dir).use { it.setup() }
            val disk = object : Writes() {
                override fun write(out: FileOutputStream, bytes: ByteArray) {
                    if (cut < 0) {
                        trace.add(null)
                        steps.add(bytes.size)
                    }
                    if (index++ == cut) {
                        out.write(bytes, 0, prefix)
                        throw IOException()
                    }
                    super.write(out, bytes)
                }
                override fun after(step: Step) {
                    if (cut < 0) {
                        trace.add(step)
                        steps.add(-1)
                    }
                    if (index++ == cut) throw IOException()
                }
            }
            val injectResultFault = cut >= resultWrite
            if (cut < 0 || injectResultFault) LocalStore.open(dir, disk = disk).use { it.change(dir, injectResultFault) }
            else assertFailsWith<StoreError.Io> {
                LocalStore.open(dir, disk = disk).use { it.change(dir, injectResultFault) }
            }
            LocalStore.open(dir).use { it.verify(dir) }
            assertFalse(Files.exists(dir.resolve("pending.tmp")))
        }
        attempt(-1)
        assertEquals(expected, trace)
        println("Số điểm cắt: " + steps.sumOf { if (it < 0) 1 else it + 1 })
        steps.forEachIndexed { index, length ->
            if (length < 0) attempt(index)
            else for (prefix in 0..length) attempt(index, prefix)
        }
    }
}
