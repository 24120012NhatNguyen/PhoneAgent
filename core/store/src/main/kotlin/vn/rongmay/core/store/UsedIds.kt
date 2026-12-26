package vn.rongmay.core.store

import java.nio.ByteBuffer
import java.security.MessageDigest
import vn.rongmay.core.contract.Outcome
import vn.rongmay.core.contract.SkillResult

// Chỉ giữ dấu của hai ID và phiên bản cao nhất, tách khỏi vòng đời của sổ và bản dự phòng.
// Chia theo byte đầu để mỗi lần duyệt chỉ phải đọc lại hai phần nhỏ.
private const val HASH = 32
private const val ROW = 2 * HASH + Long.SIZE_BYTES

internal class UsedIds(private val turnId: String, private val taskId: String) {
    private val turn = digest(turnId)
    private val task = digest(taskId)

    private fun digest(id: String) = MessageDigest.getInstance("SHA-256").digest(id.encodeToByteArray())

    private fun LocalStore.index(kind: String, key: ByteArray, other: ByteArray, write: Long?): Long {
        val name = "used-$kind-${key[0].toInt() and 255}"
        val block = load(name)
        val data = block?.bytes ?: byteArrayOf()
        if (data.size % ROW != 0 || block != null && block.version != 1) corrupt(name)
        val buffer = ByteBuffer.wrap(data)
        var offset = 0
        while (offset < data.size) {
            if (key.indices.all { key[it] == data[offset + it] }) {
                if (other.indices.any { other[it] != data[offset + HASH + it] }) throw StoreError.Conflict()
                break
            }
            offset += ROW
        }
        val previous = if (offset == data.size) 0L else buffer.getLong(offset + 2 * HASH)
        if (write != null && write > previous) {
            val updated = if (offset == data.size) data.copyOf(offset + ROW) else data
            ByteBuffer.wrap(updated).position(offset).put(key).put(other).putLong(write)
            save(name, Block(1, updated))
        }
        return previous
    }

    fun latest(store: LocalStore, log: List<SkillResult>): SkillResult? {
        val found = log.find { it.taskId == taskId || it.turnId == turnId }
        if (found != null && (found.turnId != turnId || found.taskId != taskId)) throw StoreError.Conflict()
        val revision = maxOf(store.index("turn", turn, task, null), store.index("task", task, turn, null))
        return if (revision > (found?.revision ?: 0)) SkillResult(turnId, taskId, revision, Outcome.Unknown)
            else found
    }

    fun remember(store: LocalStore, revision: Long) {
        store.index("turn", turn, task, revision)
        store.index("task", task, turn, revision)
    }
}
