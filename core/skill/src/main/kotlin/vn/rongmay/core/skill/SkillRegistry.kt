package vn.rongmay.core.skill

import vn.rongmay.core.contract.*

/** App giữ nguyên hai ID khi thử lại. Chỉ rảnh tay mới mang ID phiên nghe. */
public data class Turn(
    public val turnId: String,
    public val taskId: String,
    public val revision: Long,
    public val sessionId: String? = null
) {
    init {
        // Dùng đúng luật ID và phiên bản mà bên trả kết quả yêu cầu.
        SkillResult(turnId, taskId, revision, Outcome.Cancelled)
        require(sessionId == null || sessionId.isNotBlank())
    }
}

/** Đối tượng do app xác định duy nhất, kèm nội dung thay đổi để hiển thị. */
public data class Target(public val id: String, public val revision: Long, public val preview: String) {
    init { require(id.isNotBlank() && revision > 0 && preview.isNotBlank()) }
}

public data class SessionTimer(public val sessionId: String, public val target: Target)

/** App đối chiếu thời lượng với lời chủ hoặc đúng một sở thích ghim trước khi cấp kế hoạch. */
public data class TimerPlan(
    public val seconds: Int,
    public val repeating: Boolean,
    public val local: Boolean,
    public val canNotify: Boolean,
    public val precise: Boolean,
    public val activeCount: Int
) {
    init { require(activeCount >= 0) }

    internal fun handsFree(): Boolean =
        seconds in 1..900 && !repeating && local && canNotify && precise && activeCount == 0
}

/**
 * Ảnh chụp do app cấp riêng cho lệnh đang xét. command chỉ đúng khi có lệnh thật sau
 * câu gọi. missing ghi phần chưa rõ. conditions chứa các điều kiện hiện và mở khóa đã đạt.
 * lastTimer chỉ có giá trị khi xác định duy nhất hẹn giờ vừa tạo, vẫn đang chạy.
 */
public data class DeviceState(
    public val locked: Boolean,
    public val permissions: Set<String>,
    public val revision: Long,
    public val capable: Boolean,
    public val command: Boolean,
    public val conditions: Set<String> = emptySet(),
    public val missing: String? = null,
    public val listeningSessionId: String? = null,
    public val privateScreen: Boolean = false,
    public val timer: TimerPlan? = null,
    public val lastTimer: SessionTimer? = null,
    public val target: Target? = null
)

internal class Entry(
    val definition: SkillDefinition,
    val cancelTimer: Boolean,
    val handler: (Execution) -> Outcome
) {
    fun supported(state: DeviceState): Boolean = with(definition) {
        risk != Risk.DISABLED && state.capable &&
            (visibility == "always" || visibility in state.conditions) &&
            (unlock == "always" || unlock in state.conditions) &&
            (risk != Risk.LOCAL_DATA || state.privateScreen)
    }
}

/** Danh mục trong tiến trình. Gỡ rồi thêm lại tạo mục mới, kể cả khi ID và schema giữ nguyên. */
public class SkillRegistry(internal val durable: DurableHistory? = null) {
    internal val pending = mutableMapOf<String, PolicyGate.Pending>()
    internal val history = ExecutionHistory()
    private val entries = linkedMapOf<String, Entry>()

    /** Handler đồng bộ trả kết quả thật. App chỉ đăng ký mã biên dịch cùng ứng dụng. */
    @Synchronized
    public fun register(
        definition: SkillDefinition,
        cancelTimer: Boolean = false,
        handler: (Execution) -> Outcome
    ) {
        require(definition.id !in entries) { "Trùng ID kỹ năng" }
        require(!cancelTimer || (definition.risk == Risk.TIMER && definition.schema.isEmpty())) {
            "Hủy hẹn giờ chỉ nhận đối tượng từ app"
        }
        entries[definition.id] = Entry(definition, cancelTimer, handler)
    }

    @Synchronized
    public fun remove(id: String): Boolean {
        val entry = entries.remove(id) ?: return false
        pending.values.removeAll { it.entry === entry }
        return true
    }

    @Synchronized
    public fun available(state: DeviceState): List<SkillDefinition> =
        if (state.locked) emptyList() else entries.values.filter {
            it.supported(state) && state.permissions.containsAll(it.definition.permissions)
        }.map { it.definition }

    internal fun entry(id: String): Entry? = entries[id]
    internal fun definitions(): List<SkillDefinition> = entries.values.map { it.definition }
}
