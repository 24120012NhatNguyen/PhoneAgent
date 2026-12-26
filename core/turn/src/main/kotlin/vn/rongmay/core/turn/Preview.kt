package vn.rongmay.core.turn

import java.time.*
import java.time.format.DateTimeFormatter
import java.util.Locale
import vn.rongmay.core.contract.*
import vn.rongmay.core.turn.Stage.*

private val date = DateTimeFormatter.ofPattern("dd/MM", Locale.ROOT)
private fun OffsetDateTime.hourText() = if (minute == 0) "$hour giờ" else "$hour giờ ${minute.toString().padStart(2, '0')}"
internal fun OffsetDateTime.display(): String = "${hourText()}, ngày ${format(date)}"

internal fun Draft.preview(): String {
    val old = original?.at ?: previous
    val before = when {
        old == null -> ""
        old.toLocalDate() == at.toLocalDate() -> "${old.hourText()} → "
        else -> "${old.display()} → "
    }
    return "$title · $before${at.display()}"
}

internal fun Card.ask(message: String): Card = copy(stage = ASK, text = message, canChangeDirection = false)
internal fun Card.fail(reason: String): Card = copy(
    stage = FAILED, text = "${reason.trimEnd('.', '!', '?')}. Cậu thử lại nhé."
)
internal fun Card.review(plan: Draft): Card = copy(
    stage = if (plan.uncertain) ASK else DRAFT, draft = plan, result = null, canChangeDirection = plan.previous != null,
    text = plan.preview() + if (plan.uncertain) ". Cậu muốn sớm hơn hay muộn hơn?" else ". Cậu duyệt nhé?"
)

internal fun Card.resolve(
    router: IntentRouter, reader: TimeReader, available: List<SkillDefinition>,
    focus: List<Reminder>, start: ClockSnapshot
): Card {
    if (source.isBlank() || source.length > 2000) return ask("Cậu nói ngắn gọn việc cần nhắc nhé?")
    val type = if (draft != null || focus.isNotEmpty()) "reminder" else null
    val proposal = router.route(source, available, type)
    when (proposal) {
        is IntentProposal.Clarify -> return ask(proposal.missing).copy(choices = proposal.choices)
        is IntentProposal.Chat -> return if (draft == null) copy(stage = CHAT, text = proposal.text) else ask(proposal.text)
        is IntentProposal.Unsupported -> return ask("Tớ chưa làm được việc này. Cậu sửa yêu cầu nhé?")
        is IntentProposal.Call -> Unit
    }
    val definition = available.singleOrNull { it.id == proposal.skill }
        ?: return fail("Tớ chưa có quyền hoặc kỹ năng này")
    val call = IntentProposal.Call(definition, proposal.args)
    if (call.skill == "reminder.create") {
        val title = (call.args["title"] as Argument.Text).value
        val whenText = (call.args["whenText"] as Argument.Text).value
        return when (val read = reader.read(source, whenText, start)) {
            is Reading.At -> review(Draft(call, title, read.time))
            is Reading.Ask -> ask(read.question)
            else -> ask("Cậu muốn tớ nhắc lúc nào?")
        }
    }
    if (call.skill != "reminder.update" || call.args["target"] != Argument.Text("focused_reminder"))
        return ask("Cậu muốn sửa lời nhắc nào?")
    // Chỉ câu sửa mới được gắn với lịch đang xem. Nháp tạo luôn là nháp tạo.
    val current = focus.singleOrNull()
    val base = draft?.takeIf { it.original == null || it.original == current }
    // Lời làm rõ thay thế hướng đang hỏi, không dời thêm lần nữa.
    val previous = when {
        base == null -> current?.at
        base.uncertain -> base.previous
        else -> base.at
    } ?: return ask("Cậu chọn một lời nhắc nhé?")
    val change = (call.args["change"] as Argument.Group).fields
    val minutes = (change["deltaMinutes"] as? Argument.Integer)?.value
    val reading = reader.read(source, null, start)
    if (reading is Reading.Ask) return ask(reading.question)
    if (change["op"] != Argument.Text("shift") || reading !is Reading.Shift ||
        minutes == null || minutes == 0 || minutes != reading.minutes)
        return ask("Cậu muốn sớm hay muộn hơn bao nhiêu phút?")
    val plan = base ?: Draft(call, checkNotNull(current).title, previous, current)
    return shift(plan, previous, minutes.toLong(), reading.uncertain, definition)
}

// Khi sửa nhiều lần, lệnh cập nhật luôn tính từ lịch đã lưu, bản xem trước tính cùng mốc.
internal fun Card.shift(
    plan: Draft, from: OffsetDateTime, minutes: Long, uncertain: Boolean, definition: SkillDefinition
): Card {
    val next = try {
        from.plusMinutes(minutes)
    } catch (_: DateTimeException) {
        return ask("Giờ này ngoài phạm vi lịch. Cậu chọn giờ khác nhé?")
    }
    val call = if (plan.original == null) plan.call else {
        val delta = Duration.between(plan.original.at, next).toMinutes()
        if (delta == 0L || delta !in Int.MIN_VALUE..Int.MAX_VALUE)
            return ask("Cậu muốn đổi sang giờ nào khác giờ cũ?")
        val change = Argument.Group(mapOf("op" to Argument.Text("shift"), "deltaMinutes" to Argument.Integer(delta.toInt())))
        try {
            IntentProposal.Call(definition, plan.call.args + ("change" to change))
        } catch (_: IllegalArgumentException) {
            return ask("Khoảng dời quá xa. Cậu chọn giờ gần hơn nhé?")
        }
    }
    return review(plan.copy(call = call, previous = from, at = next, uncertain = uncertain))
}
