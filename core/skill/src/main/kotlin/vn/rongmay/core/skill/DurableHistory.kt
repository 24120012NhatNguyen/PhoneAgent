package vn.rongmay.core.skill

import vn.rongmay.core.contract.Outcome
import vn.rongmay.core.contract.SkillResult

/** Chỉ gọi ngoài khóa danh mục. Ghi dấu bắt đầu bền vững trước khi gọi effect. */
public interface DurableHistory {
    public fun lookup(taskId: String): SkillResult?
    /** Dùng cả hai ID để tìm lại dấu đã bị cắt khỏi sổ. */
    public fun lookup(turn: Turn): SkillResult? = lookup(turn.taskId)
    public fun runOnce(turn: Turn, effect: () -> Outcome): SkillResult

    /** Chỉ nhận kết quả thật từ nơi thực hiện, khớp hai ID và phiên bản. */
    public fun reconcile(result: SkillResult): SkillResult
}

/** Hợp đồng của handler và bên đối soát. Khi có thể đã ghi, phải trả Unknown. */
public val Outcome.definitelyUnwritten: Boolean
    get() = this == Outcome.Cancelled || this is Outcome.Failed ||
        this is Outcome.NeedsInput || this is Outcome.NeedsConsent
