package vn.rongmay.core.store

import java.io.*
import java.nio.ByteBuffer
import java.nio.channels.FileChannel
import java.nio.channels.OverlappingFileLockException
import java.nio.file.*
import java.nio.file.StandardOpenOption.*
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.locks.ReentrantReadWriteLock
import java.util.zip.CRC32
import kotlin.concurrent.read
import kotlin.concurrent.write

public enum class Recovery { BACKUP, START_OVER }

public class Block(public val version: Int, public val bytes: ByteArray) {
    init { require(version > 0 && bytes.size <= MAX_SIZE) }
}

public sealed class StoreError(message: String) : IllegalStateException(message) {
    public class Corrupt(public val backup: Block?) : StoreError("Dữ liệu hỏng, cần kiểm tra bản dự phòng")
    public class Io : StoreError("Không thể truy cập kho")
    public class Busy : StoreError("Kho đã mở")
    public class Closed : StoreError("Kho đã đóng")
    public class Full : StoreError("Sổ đã đầy lượt chưa kết thúc")
    public class Conflict : StoreError("ID hoặc kiểu dữ liệu đã dùng")
}

private const val MAX_SIZE = 16 * 1024 * 1024
private const val FORMAT = 0x524D5301
private const val HEADER = 16
private val validName = Regex("[a-zA-Z0-9][a-zA-Z0-9._-]{0,119}")
internal fun checked(name: String): String = name.also { require(validName.matches(it)) }

private fun checksum(name: String, data: ByteArray): Int = CRC32().apply {
    update(name.encodeToByteArray())
    update(data, 4, data.size - 4)
}.value.toInt()

private fun pack(name: String, block: Block): ByteArray {
    val buffer = ByteBuffer.allocate(HEADER + block.bytes.size)
    buffer.putInt(0).putInt(FORMAT).putInt(block.version).putInt(block.bytes.size).put(block.bytes)
    buffer.putInt(0, checksum(name, buffer.array()))
    return buffer.array()
}

private fun unpack(name: String, data: ByteArray): Block? {
    if (data.size < HEADER) return null
    val buffer = ByteBuffer.wrap(data)
    if (buffer.int != checksum(name, data) || buffer.int != FORMAT) return null
    val version = buffer.int
    if (version <= 0 || buffer.int != data.size - HEADER) return null
    return Block(version, data.copyOfRange(HEADER, data.size))
}

private inline fun <T> io(action: () -> T): T = try {
    action()
} catch (_: IOException) {
    throw StoreError.Io()
} catch (_: SecurityException) {
    throw StoreError.Io()
}

// Điểm cắt cho test, kể cả ghi dở ngay bên trong một lần write.
internal enum class Step { CREATE, SYNC_FILE, CLOSE, MOVE, SYNC_DIR, DELETE }
internal open class Writes {
    open fun after(step: Step) {}
    open fun write(out: FileOutputStream, bytes: ByteArray) = out.write(bytes)
}

/** Một thư mục riêng trên hệ tệp hỗ trợ đổi tên nguyên tử. Gọi ngoài luồng giao diện. */
public class LocalStore private constructor(
    private val dir: Path,
    private val channel: FileChannel,
    internal val capacity: Int,
    private val disk: Writes
) : Closeable {
    private val lock = ReentrantReadWriteLock()
    internal val inFlight = mutableSetOf<String>()
    private val temp = dir.resolve("pending.tmp")

    public companion object {
        // Đóng kênh thứ hai có thể nhả cả khóa của kênh thứ nhất trên POSIX.
        private val active = ConcurrentHashMap.newKeySet<Path>()

        public fun open(directory: Path, capacity: Int = 128): LocalStore = open(directory, capacity, Writes())

        internal fun open(directory: Path, capacity: Int = 128, disk: Writes): LocalStore = io {
            require(capacity in 1..256)
            val dir = Files.createDirectories(directory).toRealPath()
            if (!active.add(dir)) throw StoreError.Busy()
            var channel: FileChannel? = null
            try {
                channel = FileChannel.open(dir.resolve("store.lock"), CREATE, WRITE)
                try {
                    channel.tryLock() ?: throw StoreError.Busy()
                } catch (_: OverlappingFileLockException) {
                    throw StoreError.Busy()
                }
                LocalStore(dir, channel, capacity, disk).apply { remove(temp) }
            } catch (failure: Throwable) {
                try { channel?.close() } finally { active.remove(dir) }
                throw failure
            }
        }
    }

    override fun close(): Unit = lock.write {
        if (inFlight.isNotEmpty()) throw StoreError.Busy()
        if (channel.isOpen) io {
            try { channel.close() } finally { active.remove(dir) }
        }
    }

    internal fun <T> reading(action: () -> T): T = lock.read {
        if (!channel.isOpen) throw StoreError.Closed()
        io(action)
    }

    internal fun <T> changing(action: () -> T): T = lock.write {
        if (!channel.isOpen) throw StoreError.Closed()
        io(action)
    }

    public fun read(name: String): Block? = reading { load("block-" + checked(name)) }

    public fun write(name: String, block: Block): Unit = changing { save("block-" + checked(name), block) }

    public fun recoverBlock(name: String, choice: Recovery): Unit =
        recover("block-" + checked(name), choice) {}

    internal fun recover(name: String, choice: Recovery, validate: (Block) -> Unit): Unit = changing {
        if (inFlight.isNotEmpty()) throw StoreError.Busy()
        val primary = dir.resolve("$name.bin")
        val backup = dir.resolve("$name.bak")
        val old = raw(primary)
        val spare = raw(backup)
        if (old == null && spare == null) throw StoreError.Conflict()
        fun valid(bytes: ByteArray?): Block? {
            val block = bytes?.let { unpack(name, it) } ?: return null
            return try {
                validate(block)
                block
            } catch (_: Exception) {
                null
            }
        }
        if (valid(old) != null) throw StoreError.Conflict()
        if (choice == Recovery.BACKUP && valid(spare) == null) throw StoreError.Corrupt(null)

        // Giữ nguyên cả tệp quá lớn. Không thay bản chính trước khi sao lưu bền vững.
        fun archive(path: Path) {
            val copy = dir.resolve("${path.fileName}.${java.util.UUID.randomUUID()}.damaged")
            Files.copy(path, copy)
            FileChannel.open(copy, WRITE).use { it.force(true) }
            syncDirectory()
        }
        if (old != null) archive(primary)
        when (choice) {
            Recovery.BACKUP -> install(primary, checkNotNull(spare))
            Recovery.START_OVER -> {
                if (spare != null) archive(backup)
                erase(name)
            }
        }
    }

    private fun raw(path: Path): ByteArray? = try {
        FileChannel.open(path, READ).use { input ->
            val size = input.size()
            if (size > MAX_SIZE + HEADER) return ByteArray(0)
            val buffer = ByteBuffer.allocate(size.toInt())
            while (buffer.hasRemaining()) if (input.read(buffer) < 0) return ByteArray(0)
            buffer.array()
        }
    } catch (_: NoSuchFileException) {
        null
    }

    internal fun corrupt(name: String): Nothing {
        throw StoreError.Corrupt(raw(dir.resolve("$name.bak"))?.let { unpack(name, it) })
    }

    internal fun load(name: String): Block? {
        val data = raw(dir.resolve("$name.bin"))
        if (data != null) return unpack(name, data) ?: corrupt(name)
        if (raw(dir.resolve("$name.bak")) != null) corrupt(name)
        return null
    }

    private fun syncDirectory() {
        FileChannel.open(dir, READ).use { it.force(true) }
        disk.after(Step.SYNC_DIR)
    }

    private fun install(path: Path, bytes: ByteArray) {
        FileOutputStream(temp.toFile()).use { stream ->
            disk.after(Step.CREATE)
            disk.write(stream, bytes)
            stream.fd.sync()
            disk.after(Step.SYNC_FILE)
        }
        disk.after(Step.CLOSE)
        Files.move(temp, path, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING)
        disk.after(Step.MOVE)
        syncDirectory()
    }

    internal fun save(name: String, block: Block) {
        val old = load(name)
        val backup = dir.resolve("$name.bak")
        if (old != null) install(backup, pack(name, old))
        val next = pack(name, block)
        install(dir.resolve("$name.bin"), next)
        if (old == null) install(backup, next)
    }

    private fun remove(path: Path, force: Boolean = false) {
        val removed = Files.deleteIfExists(path)
        if (removed) disk.after(Step.DELETE)
        // Lần trước có thể đã xóa tên nhưng chưa đồng bộ được thư mục.
        if (removed || force) syncDirectory()
    }

    internal fun erase(name: String) {
        remove(temp)
        remove(dir.resolve("$name.bak"), force = true)
        remove(dir.resolve("$name.bin"), force = true)
    }
}
