package vn.rongmay.core.turn

import java.time.OffsetDateTime
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*

public fun interface IntentRouter {
    public fun route(text: String, available: List<SkillDefinition>, focusedType: String?): IntentProposal
}

/** Đọc độc lập cả câu gốc lẫn cụm giờ. Trả Ask nếu số, đơn vị hoặc giờ không khớp. */
public fun interface TimeReader {
    public fun read(source: String, whenText: String?, start: ClockSnapshot): Reading
}

public sealed interface Reading {
    public data class At(public val time: OffsetDateTime) : Reading
    public data class Shift(public val minutes: Int, public val uncertain: Boolean) : Reading
    public data class Ask(public val question: String) : Reading
}

public data class Reminder(public val id: String, public val revision: Long, public val title: String,
                           public val at: OffsetDateTime) {
    init { require(id.isNotBlank() && revision > 0 && title.isNotBlank()) }
}

/** at là giờ tuyệt đối đã duyệt. Lịch kiểm phiên bản original khi ghi, không cộng lại số phút. */
public data class Draft(
    public val call: IntentProposal.Call, public val title: String, public val at: OffsetDateTime,
    public val original: Reminder? = null, public val previous: OffsetDateTime? = null,
    public val uncertain: Boolean = false
)

/** prepare không ghi. Failed bảo đảm chưa ghi. Nếu thiếu bằng chứng, trả Unknown và tra lại theo ID. */
public interface Schedule {
    public fun prepare(turn: Turn, draft: Draft): () -> Outcome
    public fun lookup(turn: Turn): SkillResult
    public fun stop(turn: Turn): SkillResult
}

public enum class Stage {
    EMPTY, THINKING, ASK, DRAFT, RUNNING, DONE, HANDED_OFF, FAILED, CANCELLED, UNKNOWN, CHAT, HIDDEN
}

public enum class Button(public val label: String) {
    EDIT("Sửa"), CANCEL("Hủy"), APPROVE("Duyệt"), EARLIER("Sớm hơn"), LATER("Muộn hơn"),
    STOP("Dừng"), TRACK("Xem trạng thái"), VIEW("Xem lịch"), BACK("Quay lại"), RETRY("Thử lại"),
    CHECK("Kiểm tra lại"), DISMISS("Đóng")
}

public data class Card(
    public val turn: Turn, public val stage: Stage, public val text: String,
    public val source: String = "", public val draft: Draft? = null, public val result: SkillResult? = null,
    public val choices: List<String> = emptyList(),
    public val canChangeDirection: Boolean = false, public val busy: Boolean = false
) {
    public val buttons: Set<Button> get() = when (stage) {
        Stage.EMPTY, Stage.HIDDEN -> emptySet()
        Stage.THINKING -> setOf(Button.CANCEL)
        Stage.DRAFT, Stage.ASK -> buildSet {
            addAll(listOf(Button.EDIT, Button.CANCEL, Button.APPROVE))
            if (canChangeDirection) addAll(listOf(Button.EARLIER, Button.LATER))
        }
        Stage.RUNNING -> setOf(Button.STOP, Button.TRACK)
        Stage.DONE -> setOf(Button.VIEW, Button.EDIT)
        Stage.HANDED_OFF -> setOf(Button.BACK)
        Stage.FAILED -> setOf(Button.RETRY, Button.EDIT, Button.CANCEL)
        Stage.UNKNOWN -> setOf(Button.CHECK, Button.RETRY)
        Stage.CANCELLED, Stage.CHAT -> setOf(Button.DISMISS)
    }
    public val disabled: Set<Button> get() = if (busy) buttons else when (stage) {
        Stage.ASK -> setOf(Button.APPROVE)
        Stage.UNKNOWN -> setOf(Button.RETRY)
        Stage.RUNNING -> when (val running = result?.outcome as? Outcome.Running) {
            null -> setOf(Button.TRACK)
            else -> if (running.canStop) emptySet() else setOf(Button.STOP)
        }
        else -> emptySet()
    }
}
