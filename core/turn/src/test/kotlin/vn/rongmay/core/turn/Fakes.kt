package vn.rongmay.core.turn

import java.time.*
import java.util.concurrent.Executor
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*

internal const val SAMPLE = "Lượm ơi, 7 giờ tối mai nhắc tớ mang bình nước đi tập"
internal const val SHIFT = "Khoan, lùi thêm 15 phút"
internal const val EARLY = "Sớm hơn 10 phút nhé"
internal const val TITLE = "Mang bình nước đi tập"
internal val TOMORROW = OffsetDateTime.parse("2026-12-26T19:00:00+07:00")
internal val START = ClockSnapshot(Instant.parse("2026-12-25T10:00:00Z"), ZoneId.of("Asia/Ho_Chi_Minh"), 0)
internal val SAVED = Reminder("lịch-04", 8, TITLE, TOMORROW)
internal val READY = DeviceState(false, setOf("alarm"), 1, true, true)
internal fun success(at: OffsetDateTime) = Outcome.Succeeded(Evidence.Scheduled(at, Precision.EXACT), NextAction.EDIT)
internal fun Turn.result(outcome: Outcome) = SkillResult(turnId, taskId, revision, outcome)

private fun skill(id: String, risk: Risk, schema: Map<String, Parameter>) = SkillDefinition(
    id, schema, listOf("alarm"), risk, "always", "always", listOf(SAMPLE), emptyList(),
    Reactions("look", "wait", "tie_bell", "quiet", "idle")
)
internal val create = skill("reminder.create", Risk.REMINDER, mapOf(
    "title" to Parameter.Text(80), "whenText" to Parameter.Text(80)
))
internal val update = skill("reminder.update", Risk.CONFIRM, mapOf(
    "target" to Parameter.Literal("focused_reminder"),
    "change" to Parameter.Group(mapOf("op" to Parameter.Literal("shift"),
        "deltaMinutes" to Parameter.Integer(-1440, 1440, nonZero = true)))
))

internal class FakeRouter : IntentRouter {
    var response: IntentProposal? = null
    var context: String? = null
    var hook: () -> Unit = {}
    var delta = 15
    override fun route(text: String, available: List<SkillDefinition>, focusedType: String?): IntentProposal {
        hook()
        context = focusedType
        return response ?: when (text) {
            SAMPLE -> IntentProposal.Call(create, mapOf(
                "title" to Argument.Text(TITLE), "whenText" to Argument.Text("7 giờ tối mai")))
            SHIFT, EARLY -> IntentProposal.Call(update, mapOf(
                "target" to Argument.Text("focused_reminder"),
                "change" to Argument.Group(mapOf("op" to Argument.Text("shift"),
                    "deltaMinutes" to Argument.Integer(delta)))))
            else -> IntentProposal.Clarify("Cậu chọn buổi nào?", listOf("Sáng", "Tối"))
        }
    }
}

internal class FakeTime : TimeReader {
    var captured: ClockSnapshot? = null
    var shift: Reading = Reading.Shift(15, true)
    var absolute: Reading = Reading.At(TOMORROW)
    override fun read(source: String, whenText: String?, start: ClockSnapshot): Reading {
        captured = start
        return when {
            source == SAMPLE && whenText == "7 giờ tối mai" -> absolute
            (source == SHIFT || source == EARLY) && whenText == null -> shift
            else -> Reading.Ask("Cậu nói lại giờ nhé?")
        }
    }
}

internal class FakeQueue : Executor {
    val tasks = ArrayDeque<Runnable>()
    override fun execute(command: Runnable) { tasks.addLast(command) }
    fun step() { tasks.removeFirstOrNull()?.run() }
}

internal class FakeSchedule : Schedule {
    val attempts = mutableListOf<Pair<Turn, Draft>>()
    val writes = mutableListOf<Draft>()
    var answer: Outcome? = null
    var checked: SkillResult? = null
    var prepareHook: () -> Unit = {}
    var effectHook: () -> Unit = {}
    var checks = 0
    override fun prepare(turn: Turn, draft: Draft): () -> Outcome {
        prepareHook()
        return {
            attempts += turn to draft
            effectHook()
            val outcome = answer ?: success(draft.at)
            if (outcome is Outcome.Succeeded) writes.add(draft)
            outcome
        }
    }
    override fun lookup(turn: Turn): SkillResult {
        checks++
        return checked ?: turn.result(Outcome.Unknown)
    }
    override fun stop(turn: Turn): SkillResult = turn.result(Outcome.Cancelled)
}

internal class Fixture(executor: Executor? = null, latest: Instant = TOMORROW.plusYears(1).toInstant(),
                       changed: () -> Unit = {}) {
    val queue = FakeQueue()
    val router = FakeRouter()
    val clock = FakeClock(START)
    val time = FakeTime()
    val schedule = FakeSchedule()
    val turn = ConversationTurn(clock, router, time, schedule, listOf(create, update), READY,
        latest, executor ?: queue, changed)
    val card get() = turn.card
    val writes get() = schedule.writes
    fun drain() { while (queue.tasks.isNotEmpty()) queue.step() }
    fun send(text: String = SAMPLE) { turn.send(text); drain() }
    fun approve() { turn.approve(card.turn); drain() }
    fun focus(vararg reminders: Reminder) { turn.environment(READY, true, reminders.toList()) }
}
