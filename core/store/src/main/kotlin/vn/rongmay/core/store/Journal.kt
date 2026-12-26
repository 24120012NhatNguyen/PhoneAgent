package vn.rongmay.core.store

import java.io.*
import vn.rongmay.core.contract.ContractJson
import vn.rongmay.core.contract.Outcome
import vn.rongmay.core.contract.SkillResult
import vn.rongmay.core.skill.DurableHistory
import vn.rongmay.core.skill.Turn
import vn.rongmay.core.skill.definitelyUnwritten

internal fun encode(write: DataOutputStream.() -> Unit): Block {
    val bytes = ByteArrayOutputStream()
    DataOutputStream(bytes).use(write)
    return Block(1, bytes.toByteArray())
}

internal fun <T> LocalStore.decode(name: String, read: DataInputStream.() -> T): T? {
    val block = load(name) ?: return null
    return try {
        require(block.version == 1)
        val input = DataInputStream(ByteArrayInputStream(block.bytes))
        input.run(read).also { require(input.available() == 0) }
    } catch (conflict: StoreError.Conflict) {
        throw conflict
    } catch (_: Exception) {
        corrupt(name)
    }
}

private const val JOURNAL = "journal"
private val SkillResult.unresolved: Boolean get() = outcome == Outcome.Unknown || outcome is Outcome.Running

private fun parseJournal(block: Block): MutableList<SkillResult> {
    require(block.version == 1)
    val input = DataInputStream(ByteArrayInputStream(block.bytes))
    val size = input.readInt()
    require(size in 0..256)
    val turns = mutableSetOf<String>()
    val tasks = mutableSetOf<String>()
    val entries = MutableList(size) {
        val pending = input.readBoolean()
        val result = ContractJson.skillResult(input.readUTF())
        require(!pending || result.outcome == Outcome.Unknown)
        require(turns.add(result.turnId) && tasks.add(result.taskId))
        result
    }
    require(input.available() == 0)
    return entries
}

private fun LocalStore.entries(): MutableList<SkillResult> {
    val block = load(JOURNAL) ?: return mutableListOf()
    return try {
        parseJournal(block)
    } catch (_: Exception) {
        corrupt(JOURNAL)
    }
}

private fun LocalStore.persist(entries: List<SkillResult>) = save(JOURNAL, encode {
    writeInt(entries.size)
    entries.forEach {
        writeBoolean(it.outcome == Outcome.Unknown)
        writeUTF(ContractJson.encode(it))
    }
})

/** Chỉ chọn sau khi đã đối chiếu dữ liệu ngoài kho. Bản dự phòng có thể thiếu lượt mới. */
public fun LocalStore.recoverJournal(choice: Recovery): Unit =
    recover(JOURNAL, choice) { parseJournal(it) }

public fun LocalStore.lookup(taskId: String): SkillResult? = reading {
    entries().find { it.taskId == taskId }
}

/** App mở lại có thể liệt kê cả những lượt cần đối soát khi sổ đầy. */
public fun LocalStore.journalEntries(): List<SkillResult> = reading { entries() }

private fun LocalStore.reserve(log: MutableList<SkillResult>, result: SkillResult) {
    log.removeAll { it.taskId == result.taskId }
    while (log.size >= capacity) {
        val index = log.indexOfFirst { !it.unresolved }
        if (index < 0) throw StoreError.Full()
        val retired = log.removeAt(index)
        // Bảo vệ cả biên nhận v1 có từ trước khi lưu dấu ID riêng.
        UsedIds(retired.turnId, retired.taskId).remember(this, retired.revision)
    }
    log.add(result)
}

/** Không thay kết quả đã chốt, kể cả khi bên tra cứu trả lời muộn. */
public fun LocalStore.reconcile(result: SkillResult): SkillResult = changing {
    val log = entries()
    val ids = UsedIds(result.turnId, result.taskId)
    val current = ids.latest(this, log)
    if (current?.revision != result.revision) throw StoreError.Conflict()
    if (result.taskId in inFlight) throw StoreError.Busy()
    if (current == result) return@changing result
    if (!current.unresolved) throw StoreError.Conflict()
    val index = log.indexOf(current)
    if (index < 0) reserve(log, result) else log[index] = result
    ids.remember(this, result.revision)
    persist(log)
    result
}

/** Lượt dở giữ chỗ đến khi đối soát. Tác dụng chạy ngoài khóa và có thể dùng lại kho. */
public fun LocalStore.runOnce(turnId: String, taskId: String, revision: Long, effect: () -> Outcome): SkillResult {
    val started = SkillResult(turnId, taskId, revision, Outcome.Unknown)
    val previous = changing {
        val log = entries()
        val ids = UsedIds(turnId, taskId)
        val seen = ids.latest(this, log)
        if (seen != null) {
            if (seen.revision == revision) return@changing seen
            if (revision < seen.revision || !seen.outcome.definitelyUnwritten) throw StoreError.Conflict()
        }
        reserve(log, started)
        persist(log)
        ids.remember(this, revision)
        inFlight.add(taskId)
        null
    }
    if (previous != null) return previous
    val done = try {
        started.copy(outcome = effect())
    } catch (_: IllegalArgumentException) {
        // Handler đã vào tác dụng nhưng không dựng được biên nhận hợp lệ.
        started
    } catch (failure: Throwable) {
        changing { inFlight.remove(taskId) }
        throw failure
    }
    return changing {
        inFlight.remove(taskId)
        if (done == started) return@changing started
        // FileChannel đóng ngay nếu luồng đang mang cờ ngắt từ bước chuẩn bị.
        val interrupted = Thread.interrupted()
        try {
            val log = entries()
            val index = log.indexOf(started)
            if (index < 0) throw StoreError.Conflict()
            log[index] = done
            persist(log)
            done
        } catch (_: Exception) {
            // Có thể đã ghi lịch, kể cả khi biên nhận không mã hóa được.
            started
        } finally {
            if (interrupted) Thread.currentThread().interrupt()
        }
    }
}

public class StoreHistory(private val store: LocalStore) : DurableHistory {
    override fun lookup(taskId: String): SkillResult? = store.lookup(taskId)
    override fun lookup(turn: Turn): SkillResult? = store.reading {
        UsedIds(turn.turnId, turn.taskId).latest(store, store.entries())
    }
    override fun runOnce(turn: Turn, effect: () -> Outcome): SkillResult {
        var entered = false
        return try {
            store.runOnce(turn.turnId, turn.taskId, turn.revision) {
                entered = true
                effect()
            }
        } catch (error: StoreError) {
            if (entered || error is StoreError.Conflict || error is StoreError.Busy) throw error
            val reason = if (error is StoreError.Full) "Sổ đã đầy. Cậu kiểm tra các lượt dở nhé"
                else "Tớ chưa mở được sổ. Cậu kiểm tra kho lưu nhé"
            SkillResult(turn.turnId, turn.taskId, turn.revision, Outcome.Failed(reason))
        }
    }
    override fun reconcile(result: SkillResult): SkillResult = store.reconcile(result)
}
