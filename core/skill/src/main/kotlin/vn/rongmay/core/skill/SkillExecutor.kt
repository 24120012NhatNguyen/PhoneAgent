package vn.rongmay.core.skill

import java.util.concurrent.CancellationException
import java.util.concurrent.CompletableFuture
import vn.rongmay.core.contract.*

/** Handler có thể dừng giữa chừng. Nếu đã ghi, phải trả kết quả thật kể cả khi chủ vừa hủy. */
public class Execution internal constructor(
    public val request: Request,
    private val registry: SkillRegistry,
    private val current: () -> Boolean
) {
    @Volatile
    public var cancelled: Boolean = false
        internal set
    private var attempted = false
    internal var writeOutcome: Outcome? = null
        private set
    internal val canStop: Boolean get() = !attempted && !cancelled

    /** Nếu có bước chuẩn bị, đặt lần ghi vào đây để kiểm lại ngay sau bước đó. */
    public fun effect(write: (Request) -> Outcome): Outcome {
        // Hủy và giành lượt ghi dùng cùng khóa. Không giữ khóa trong lúc ghi thật.
        synchronized(registry) {
            if (attempted) return Outcome.Failed("Đã dùng lượt ghi")
            attempted = true
            if (cancelled || Thread.currentThread().isInterrupted) return Outcome.Cancelled
            if (!current()) return Outcome.Failed("Lệnh đã hết hiệu lực")
        }
        writeOutcome = Outcome.Unknown
        return write(request).also { writeOutcome = it }
    }
}

internal class Job(val turn: Turn, val allowIdentity: Any?) {
    var execution: Execution? = null
    val result = CompletableFuture<SkillResult>()
}

// Chỉ đọc và sửa khi giữ khóa danh mục. Không giữ tham số hay handler sau khi xong.
internal class ExecutionHistory {
    val startingTimers = mutableSetOf<String>()
    val byTurn = mutableMapOf<String, Job>()
    val byTask = mutableMapOf<String, Job>()

    fun remember(job: Job) {
        byTurn[job.turn.turnId] = job
        byTask[job.turn.taskId] = job
    }
}

/** Chạy đồng bộ ngoài luồng giao diện. Tra theo ID thay vì đợi nếu cần hiển thị tiến trình. */
public class SkillExecutor internal constructor(private val gate: PolicyGate) {
    private val history = gate.registry.history
    private val durable = gate.registry.durable

    internal fun occupied(turn: Turn): Boolean {
        val job = history.byTurn[turn.turnId] ?: history.byTask[turn.taskId] ?: return false
        return job.turn.turnId != turn.turnId || job.turn.taskId != turn.taskId ||
            job.turn.revision >= turn.revision || job.result.getNow(null)?.outcome?.definitelyUnwritten != true
    }

    public fun lookup(taskId: String): SkillResult? {
        synchronized(gate.registry) {
            val job = history.byTask[taskId]
            if (job != null) return job.result.getNow(job.turn.result(Outcome.Running(job.execution?.canStop == true)))
        }
        return durable?.lookup(taskId)
    }

    public fun reconcile(result: SkillResult): SkillResult {
        val store = checkNotNull(durable)
        val resolved = store.reconcile(result)
        synchronized(gate.registry) {
            val job = history.byTask[result.taskId]
            if (job != null && job.result.isDone && job.turn.turnId == resolved.turnId) {
                // Bản mới có thể đã bị sổ từ chối khi bản cũ còn dở.
                val same = job.turn.revision == resolved.revision
                if (!same && job.result.join().outcome != Outcome.Unknown) return resolved
                val updated = Job(job.turn.copy(revision = resolved.revision), if (same) job.allowIdentity else null)
                updated.result.complete(resolved)
                history.remember(updated)
            }
        }
        return resolved
    }

    public fun cancel(turn: Turn): Boolean {
        val cancelled = synchronized(gate.registry) {
            val job = history.byTurn[turn.turnId]
            if (job?.turn == turn) {
                val execution = job.execution ?: return false
                if (!execution.canStop) return false
                execution.cancelled = true
                return true
            }
            if (occupied(turn)) return false
            val decision = gate.discard(turn) ?: return false
            Job(turn, (decision as? Decision.Allow)?.identity).also(history::remember)
        }
        return complete(cancelled) { Outcome.Cancelled }.outcome == Outcome.Cancelled
    }

    public fun execute(allow: Decision.Allow): SkillResult {
        val request = allow.request
        val turn = request.turn
        val (job, entry) = synchronized(gate.registry) {
            val existing = history.byTurn[turn.turnId]
            if (existing != null && existing.turn == turn) {
                if (existing.allowIdentity !== allow.identity) return turn.result(Outcome.Failed("Lệnh đã hết hiệu lực"))
                return@synchronized existing to null
            }
            if (occupied(turn)) return turn.result(Outcome.Failed("ID đã dùng"))
            val entry = gate.consume(allow, request) ?: return turn.result(Outcome.Failed("Lệnh đã hết hiệu lực"))
            val job = Job(turn, allow.identity)
            job.execution = Execution(request, gate.registry) {
                job.execution != null && gate.valid(entry, allow, request)
            }
            if (request.timer != null) history.startingTimers += turn.turnId
            history.remember(job)
            job to entry
        }
        // Đợi hoặc chạy ngoài khóa để lượt khác, nút dừng và tra cứu luôn dùng được.
        if (entry == null) return job.result.join()
        return complete(job) { runHandler(entry, checkNotNull(job.execution)) }
    }

    private fun complete(job: Job, handler: () -> Outcome): SkillResult {
        val turn = job.turn
        var result = turn.result(Outcome.Unknown)
        try {
            result = durable?.runOnce(turn, handler) ?: turn.result(handler())
        } catch (_: InterruptedException) {
            Thread.currentThread().interrupt()
        } catch (_: Exception) {
            // Có thể lỗi sau khi đổi tên. Chặn thử lại cho đến khi có biên nhận.
            return result
        } finally {
            synchronized(gate.registry) {
                history.startingTimers.remove(turn.turnId)
                job.execution = null
                job.result.complete(result)
            }
        }
        return result
    }

    private fun runHandler(entry: Entry, execution: Execution): Outcome {
        val outcome = try {
            if (execution.cancelled) Outcome.Cancelled else entry.handler(execution)
        } catch (_: CancellationException) {
            Outcome.Cancelled
        } catch (_: InterruptedException) {
            Thread.currentThread().interrupt()
            Outcome.Cancelled
        } catch (_: Exception) {
            Outcome.Failed("Không thực hiện được kỹ năng")
        }
        // Lỗi sau khi vào write không chứng minh chưa ghi. Giữ kết quả thật nếu đã có.
        return execution.writeOutcome ?: outcome
    }

    private fun Turn.result(outcome: Outcome): SkillResult = SkillResult(turnId, taskId, revision, outcome)
}
