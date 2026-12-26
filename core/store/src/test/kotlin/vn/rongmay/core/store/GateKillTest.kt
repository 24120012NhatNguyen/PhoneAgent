package vn.rongmay.core.store

import java.io.File
import java.io.FileOutputStream
import java.nio.file.Files
import java.nio.file.Path
import java.util.concurrent.TimeUnit
import kotlin.random.Random
import kotlin.test.*
import org.junit.jupiter.api.io.TempDir
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*
import vn.rongmay.core.turn.ConversationTurn

private fun gate(store: LocalStore, write: () -> Outcome): PolicyGate {
    val registry = SkillRegistry(StoreHistory(store))
    registry.register(reminder) { execution -> execution.effect { write() } }
    return PolicyGate(registry) { turn, _ -> DeviceState(false, emptySet(), turn.revision, true, true) }
}

private fun PolicyGate.permit(turn: Turn) =
    decide(turn, request("Nhắc việc")) as Decision.Allow

private fun PolicyGate.run(turn: Turn) = executor.execute(permit(turn)).outcome

// Mỗi lần ghi gồm hai lần thay tệp. Cắt cả giữa một lần ghi byte.
internal object GateChild {
    @JvmStatic fun main(args: Array<String>) {
        val dir = Path.of(args[0])
        fun point(label: String) {
            if (label == args[1]) {
                println(label)
                ProcessBuilder("kill", "-KILL", ProcessHandle.current().pid().toString()).start().waitFor()
                error("SIGKILL không tới")
            }
        }
        val random = Random(args[2].toInt())
        val diskRandom = Random(args[2].toInt().inv())
        var armed = false
        val disk = object : Writes() {
            var step = 0
            override fun after(step: Step) { if (armed) point("disk${++this.step}") }
            override fun write(out: FileOutputStream, bytes: ByteArray) {
                val prefix = diskRandom.nextInt(1, bytes.size)
                out.write(bytes, 0, prefix)
                if (armed) point("disk${++step}")
                out.write(bytes, prefix, bytes.size - prefix)
            }
        }
        val store = LocalStore.open(dir, 1, disk)
        ConversationReplay(dir, store).play(random, args[1], { armed = true }, ::point)
        error("Không tới điểm cắt")
    }
}

// Mô phỏng lịch bên ngoài kho. Mỗi tác dụng thêm đúng một byte, kể cả khi ID trùng.
internal fun append(dir: Path) = FileOutputStream(dir.resolve("effects").toFile(), true).use {
    it.write(1)
    it.fd.sync()
}

internal class GateKillTest {
    @TempDir lateinit var root: Path
    private val classpath = listOf(GateChild::class, ConversationTurn::class,
        LocalStore::class, PolicyGate::class, Outcome::class, Unit::class)
        .joinToString(File.pathSeparator) { File(it.java.protectionDomain.codeSource.location.toURI()).path }

    @Test fun noReplayAfterEvictionOrRecovery() {
        val old = Turn("turn", "task", 2)
        for (mode in listOf(null, Recovery.BACKUP, Recovery.START_OVER)) {
            val dir = root.resolve("$mode")
            LocalStore.open(dir, 1).use { store ->
                store.runOnce("prior", "prior", 1) { Outcome.Cancelled }
                assertFailsWith<IllegalStateException> {
                    store.runOnce(old.turnId, old.taskId, old.revision) {
                        append(dir)
                        error("Mất biên nhận")
                    }
                }
                if (mode == null) {
                    store.reconcile(SkillResult(old.turnId, old.taskId, old.revision, saved))
                    store.runOnce("next", "next", 1) { Outcome.Cancelled }
                } else {
                    Files.write(dir.resolve("journal.bin"), byteArrayOf(1))
                    store.recoverJournal(mode)
                }
            }
            LocalStore.open(dir, 1).use { store ->
                val replay = gate(store) { append(dir); saved }
                assertEquals(Outcome.Unknown, replay.run(old))
                assertEquals(Outcome.Unknown, gate(store) { fail() }.run(old.copy(revision = 3)))
                val truth = SkillResult(old.turnId, old.taskId, old.revision, saved)
                assertEquals(truth, replay.executor.reconcile(truth))
                assertEquals(saved, gate(store) { fail() }.run(old))
                assertEquals(1L, dir.resolve("effects").toFile().length())
            }
        }
    }

    @Test fun sameGateCanRetryAfterRepairBeforeMarker() {
        LocalStore.open(root).use { store ->
            store.runOnce("prior", "prior", 1) { Outcome.Cancelled }
            Files.write(root.resolve("journal.bin"), byteArrayOf(1))
            val turn = Turn("new", "new", 1)
            var calls = 0
            val gate = gate(store) { calls++; saved }
            assertIs<Outcome.Failed>(gate.run(turn))
            assertEquals(0, calls)
            store.recoverJournal(Recovery.BACKUP)
            assertEquals(saved, gate.run(turn.copy(revision = 2)))
            assertEquals(1, calls)
        }
    }

    @Test fun killAndReplay() {
        for (seed in System.getProperty("killSeed").split(",")) runSeed(seed.toInt())
    }

    private fun runSeed(seed: Int) {
        val random = Random(seed)
        val cuts = (1..48).map { "disk$it" } + listOf("before", "prepare", "enter", "written", "after")
        val count = if (java.lang.Boolean.getBoolean("dayDu")) 1500 else 150
        val points = mutableListOf("written")
        while (points.size < count) points += cuts.shuffled(random)
        (points.take(count) + extraCuts.shuffled(random)).forEachIndexed { index, point ->
            val dir = Files.createDirectory(root.resolve("$seed-$index"))
            val warm = random.nextBoolean()
            if (warm) LocalStore.open(dir).use { it.runOnce("old", "old", 1) { Outcome.Cancelled } }
            try {
                kill(dir, point, random.nextInt())
                val (turn, task, revision, snapshot, prior) = Files.readString(dir.resolve("card")).split(" ")
                val original = Turn(turn, task, revision.toLong())
                // Thử độc lập hai đường mở lại trên cùng ảnh đĩa sau SIGKILL.
                val copy = Files.createDirectory(dir.resolve("copy"))
                Files.list(dir).use { paths ->
                    paths.filter { Files.isRegularFile(it) && it.fileName.toString() != "store.lock" }
                        .forEach { Files.copy(it, copy.resolve(it.fileName)) }
                }
                LocalStore.open(copy, 1).use {
                    ConversationReplay(copy, it).reopen(original.copy(revision = snapshot.toLong()), random)
                }
                if (index < count) replay(dir, point, warm || prior.toBoolean(), original)
            } catch (e: Throwable) {
                throw AssertionError("Hạt $seed, vòng $index, điểm $point, có sổ=$warm", e)
            }
        }
        println("Hạt $seed đạt ${count + extraCuts.size} lần SIGKILL")
    }

    private fun kill(dir: Path, point: String, seed: Int) {
        val child = ProcessBuilder(
            File(System.getProperty("java.home"), "bin/java").path, "-Xmx32m", "-XX:TieredStopAtLevel=1",
            "-XX:+UseSerialGC", "-cp", classpath, GateChild::class.java.name, "$dir", point, "$seed"
        ).redirectError(ProcessBuilder.Redirect.INHERIT).start()
        try {
            assertTrue(child.waitFor(15, TimeUnit.SECONDS))
            assertEquals(137, child.exitValue())
            assertEquals(point, child.inputStream.bufferedReader().readLine())
        } finally {
            if (child.isAlive) child.destroyForcibly()
        }
    }

    private fun replay(dir: Path, point: String, warm: Boolean, original: Turn) = LocalStore.open(dir, 1).use { store ->
        val effects = dir.resolve("effects").toFile()
        val step = point.removePrefix("disk").toIntOrNull()
        // 12 bước ghi dấu bắt đầu, 24 bước lưu hai dấu ID, 12 bước chốt biên nhận.
        val committed = point == "after" || step != null && step >= 47
        val started = point != "before" && (step == null || step >= if (warm) 11 else 5)
        val written = point in listOf("after", "written") || step != null && step > 36
        assertEquals(if (written) 1L else 0L, effects.length())
        val gate = gate(store) { append(dir); saved }
        val result = gate.run(original)
        assertTrue(effects.length() <= 1, "Đã ghi hai lần")
        assertEquals(if (started && !committed) Outcome.Unknown else saved, result)
        assertEquals(result, gate.executor.lookup(original.taskId)?.outcome)
        val edited = original.copy(revision = original.revision + 1)
        val blocked = gate(store) { fail("Sửa khi chưa rõ hoặc đã ghi") }.run(edited)
        assertEquals(Outcome.Unknown, blocked)
        if (result == Outcome.Unknown) {
            val actual = if (written) saved else Outcome.Failed("Chưa ghi")
            val receipt = SkillResult(original.turnId, original.taskId, original.revision, actual)
            assertEquals(receipt, gate.executor.reconcile(receipt))
            assertEquals(receipt, store.lookup(original.taskId))
            if (!written) assertEquals(saved, gate.run(edited))
            else assertIs<Decision.Denied>(gate.decide(edited, request("Nhắc việc")))
        }
        assertEquals(1L, effects.length())
        // Trần một chỗ. Đối soát xong phải nhận được lượt mới và lưu cả hủy.
        val fresh = Turn("new", "next", 1)
        val next = gate(store) { fail("Đã hủy") }
        next.permit(fresh)
        assertTrue(next.executor.cancel(fresh))
        assertEquals(Outcome.Cancelled, gate(store) { fail("Quên hủy") }.run(fresh))
        assertEquals(saved, gate(store) { saved }.run(fresh.copy(revision = 2)))
        assertFalse(Files.exists(dir.resolve("pending.tmp")))
    }
}
