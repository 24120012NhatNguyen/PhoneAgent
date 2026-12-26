package vn.rongmay.core.store

import java.io.File
import java.nio.file.Path
import java.util.concurrent.TimeUnit
import org.junit.jupiter.api.io.TempDir
import kotlin.test.*
import vn.rongmay.core.contract.*

internal class ProcessTest {
    @TempDir lateinit var dir: Path

    @Test fun secondProcessCannotEnterAndDeathAfterEffectReleasesLock() {
        val classpath = listOf(CrashWorker::class, LocalStore::class, Outcome::class, Unit::class)
            .joinToString(File.pathSeparator) { File(it.java.protectionDomain.codeSource.location.toURI()).path }
        LocalStore.open(dir).use {
            assertFailsWith<StoreError.Busy> { LocalStore.open(dir) }
            val child = ProcessBuilder(
                File(System.getProperty("java.home"), "bin/java").path, "-Xmx32m", "-cp", classpath,
                CrashWorker::class.java.name, dir.toString()
            ).start()
            try {
                assertTrue(child.waitFor(15, TimeUnit.SECONDS))
                assertEquals(73, child.exitValue())
            } finally {
                if (child.isAlive) child.destroyForcibly()
            }
        }
        LocalStore.open(dir.resolve("child")).use { store ->
            assertContentEquals(byteArrayOf(42), store.read("effect")!!.bytes)
            assertEquals(Outcome.Unknown, store.runOnce("a", "b", 1) { fail("Lặp tác dụng") }.outcome)
        }
    }
}

internal object CrashWorker {
    @JvmStatic fun main(args: Array<String>) {
        val dir = Path.of(args.single())
        try {
            LocalStore.open(dir).close()
            error("Mở trùng kho")
        } catch (_: StoreError.Busy) {
            // Kho của tiến trình cha vẫn giữ khóa.
        }
        val store = LocalStore.open(dir.resolve("child"))
        store.runOnce("a", "b", 1) {
            store.write("effect", Block(1, byteArrayOf(42)))
            Runtime.getRuntime().halt(73)
            error("Không dừng được")
        }
    }
}
