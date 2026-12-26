package vn.rongmay.core.skill

import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

/** Thẻ duyệt và handler dùng chung đối tượng. Với cloud, chỉ call.args là nội dung được gửi. */
@ConsistentCopyVisibility
public data class Request internal constructor(
    public val turn: Turn,
    public val call: IntentProposal.Call,
    public val target: Target? = null,
    public val timer: TimerPlan? = null
)

public sealed interface Decision {
    public class Allow internal constructor(
        public val request: Request,
        internal val confirmed: Boolean = false
    ) : Decision {
        // Lịch sử giữ dấu riêng của thẻ, không giữ nội dung yêu cầu.
        internal val identity = Any()
    }
    public data object NeedUnlock : Decision
    public data class NeedPermission(public val missing: Set<String>) : Decision
    public class NeedConfirmation internal constructor(public val preview: Request) : Decision
    public data class NeedClarification(public val missing: String) : Decision
    public data class Denied(public val reason: String) : Decision
}

/**
 * Dùng một cổng và executor của nó suốt vòng đời danh mục. state đọc trạng thái hiện tại
 * cho đúng lượt và đề xuất, không làm I/O hay gọi ngược vào cổng khi đang giữ khóa.
 */
public class PolicyGate(
    internal val registry: SkillRegistry,
    private val state: (Turn, IntentProposal.Call) -> DeviceState
) {
    internal class Pending(val owner: PolicyGate, val entry: Entry, val decision: Decision, val turn: Turn)

    private val pending = registry.pending
    public val executor: SkillExecutor = SkillExecutor(this)

    public fun decideJson(turn: Turn, json: String): Decision = synchronized(registry) {
        val proposal = try {
            ContractJson.intentProposal(json, registry.definitions())
        } catch (_: IllegalArgumentException) {
            pending.remove(turn.turnId)
            return Denied("Đề xuất sai hợp đồng")
        }
        decide(turn, proposal)
    }

    public fun decide(turn: Turn, proposal: IntentProposal): Decision = synchronized(registry) {
        // Sửa, hỏi lại hay bỏ đề xuất đều làm mất hiệu lực cả nút duyệt lẫn lệnh cũ.
        pending.remove(turn.turnId)
        if (executor.occupied(turn)) return Denied("Lượt hoặc việc đã được xử lý")
        when (proposal) {
            is IntentProposal.Clarify -> return NeedClarification(proposal.missing)
            is IntentProposal.Chat, is IntentProposal.Unsupported -> return Denied("Không có lệnh")
            is IntentProposal.Call -> {
                val entry = registry.entry(proposal.skill) ?: return Denied("Không có kỹ năng này")
                val definition = entry.definition
                if (proposal.version != definition.version || definition.risk == Risk.DISABLED) {
                    return Denied("Kỹ năng đã tắt hoặc sai phiên bản")
                }
                // Call có thể được dựng từ khai báo khác trùng tên, kể cả khi không qua JSON.
                val call = try {
                    IntentProposal.Call(definition, proposal.args)
                } catch (_: IllegalArgumentException) {
                    return Denied("Tham số không hợp lệ")
                }
                val decision = evaluate(entry, turn, call)
                if (decision is Allow || decision is NeedConfirmation) {
                    pending[turn.turnId] = Pending(this, entry, decision, turn)
                }
                decision
            }
        }
    }

    /** Chỉ giao diện tin cậy gọi khi chủ chạm duyệt đúng thẻ này. */
    public fun confirm(review: NeedConfirmation): Decision = synchronized(registry) {
        val request = review.preview
        val entry = consume(review, request) ?: return Denied("Bản xem trước đã hết hiệu lực")
        val allow = Allow(request, confirmed = true)
        pending[request.turn.turnId] = Pending(this, entry, allow, request.turn)
        allow
    }

    // Cả xác nhận và thực thi phải giữ khóa danh mục khi lấy và dùng quyết định.
    internal fun consume(decision: Decision, request: Request): Entry? {
        val id = request.turn.turnId
        val current = pending[id] ?: return null
        if (current.owner !== this || current.decision !== decision) return null
        pending.remove(id)
        // Trong lúc chờ duyệt, lượt khác có thể đã dùng cùng ID việc.
        if (executor.occupied(request.turn)) return null
        return current.entry.takeIf { valid(it, decision, request) }
    }

    internal fun valid(entry: Entry, decision: Decision, request: Request): Boolean {
        if (registry.entry(request.call.skill) !== entry) return false
        val confirmed = decision is NeedConfirmation || (decision is Allow && decision.confirmed)
        return when (val fresh = evaluate(entry, request.turn, request.call)) {
            // Hẹn giờ khác có thể đã đăng ký thất bại, nên cùng bản nháp nay được chạy thẳng.
            is Allow -> fresh.request == request
            is NeedConfirmation -> confirmed && fresh.preview == request
            else -> false
        }
    }

    internal fun discard(turn: Turn): Decision? {
        if (pending[turn.turnId]?.turn != turn) return null
        return pending.remove(turn.turnId)?.decision
    }

    private fun evaluate(entry: Entry, turn: Turn, call: IntentProposal.Call): Decision {
        val device = try {
            state(turn, call)
        } catch (_: InterruptedException) {
            Thread.currentThread().interrupt()
            return Denied("Đã dừng kiểm tra trạng thái")
        } catch (_: Exception) {
            return Denied("Không đọc được trạng thái máy")
        }
        val voice = turn.sessionId != null
        if (!device.command || (voice && turn.sessionId != device.listeningSessionId)) {
            return Denied("Chưa nhận lệnh hoặc phiên nghe đã hết")
        }
        if (device.revision != turn.revision) return Denied("Bản đang xem đã đổi")
        if (device.locked) return NeedUnlock
        if (!entry.supported(device)) return Denied("Kỹ năng chưa dùng được ở đây")
        val missing = entry.definition.permissions.toSet() - device.permissions
        if (missing.isNotEmpty()) return NeedPermission(missing)
        device.missing?.let { return NeedClarification(it) }

        val request = Request(turn, call)
        return when (entry.definition.risk) {
            Risk.PLAY, Risk.LOCAL_DATA -> Allow(request)
            Risk.TIMER -> timerDecision(entry, request, device)
            Risk.REMINDER -> if (voice) NeedConfirmation(request) else Allow(request)
            Risk.CONFIRM -> {
                val target = device.target ?: return NeedClarification("Bạn muốn thay đổi mục nào?")
                NeedConfirmation(request.copy(target = target))
            }
            Risk.CLOUD -> NeedConfirmation(request)
            Risk.DISABLED -> Denied("Kỹ năng đã tắt")
        }
    }

    private fun timerDecision(entry: Entry, request: Request, device: DeviceState): Decision {
        val session = request.turn.sessionId
        if (entry.cancelTimer) {
            val last = device.lastTimer ?: return NeedClarification("Bạn muốn hủy hẹn giờ nào?")
            if (session != null && last.sessionId != session) return Denied("Hẹn giờ thuộc phiên khác")
            return Allow(request.copy(target = last.target))
        }
        val plan = device.timer
        val duration = request.call.args["durationSeconds"] as? Argument.Integer
        if (plan == null || plan.seconds <= 0 || duration?.value != plan.seconds) {
            return NeedClarification("Bạn muốn hẹn bao lâu?")
        }
        val full = request.copy(timer = plan)
        // Một lượt khác có thể đang đăng ký, chưa kịp xuất hiện trong số đếm của máy.
        val anotherStarting = registry.history.startingTimers.any { it != request.turn.turnId }
        return if (session == null || (plan.handsFree() && !anotherStarting)) Allow(full)
        else NeedConfirmation(full)
    }
}
