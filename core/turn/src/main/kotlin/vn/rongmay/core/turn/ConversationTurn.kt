package vn.rongmay.core.turn

import java.time.Instant
import java.time.Duration
import java.util.UUID
import java.util.concurrent.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*
import vn.rongmay.core.turn.Stage.*

/**
 * Một đối tượng cho một yêu cầu. App cấp executor nền, báo thay đổi máy ngay khi có
 * và đọc lại card sau mỗi thao tác. changed báo kết quả nền, không mang dữ liệu riêng.
 */
public class ConversationTurn(
    private val clock: AppClock, private val router: IntentRouter, private val reader: TimeReader,
    private val schedule: Schedule, definitions: List<SkillDefinition>, initial: DeviceState,
    private val latest: Instant, private val worker: Executor = ForkJoinPool.commonPool(),
    private val changed: () -> Unit = {},
    private val durable: DurableHistory? = null
) {
    private val skills = definitions.filter { it.id in setOf("reminder.create", "reminder.update") }
    private var device = initial.copy(permissions = initial.permissions.toSet(), conditions = initial.conditions.toSet())
    private var open = true
    private var focus = emptyList<Reminder>()
    private var state = Card(Turn(UUID.randomUUID().toString(), UUID.randomUUID().toString(), 1), EMPTY, "")
    private lateinit var start: ClockSnapshot
    private var job: FutureTask<Unit>? = null
    private var preparing: Thread? = null
    private var started = false
    private var routing = false
    private var cue: PetCue? = null
    private val visible get() = open && !device.locked

    public val card: Card @Synchronized get() =
        when {
            !visible -> Card(state.turn, HIDDEN, "Mở khóa và mở bảng để xem nhé.")
            started && job != null -> state.copy(busy = true)
            else -> state
        }

    @Synchronized public fun takeCue(): PetCue? =
        if (visible) cue.also { cue = null } else null

    @Synchronized public fun environment(machine: DeviceState, panelOpen: Boolean, reminders: List<Reminder>) {
        val next = machine.copy(permissions = machine.permissions.toSet(), conditions = machine.conditions.toSet())
        if (next == device && open == panelOpen && reminders == focus) return
        device = next
        open = panelOpen
        focus = if (open) reminders.toList() else emptyList()
        if (!visible && state.awaitingReview) invalidate()
        if (!started && state.stage == RUNNING) {
            invalidate()
            state = state.review(checkNotNull(state.draft))
        }
        if (!visible && state.stage == THINKING) {
            invalidate()
            state = state.ask("Cậu xem lại yêu cầu nhé?")
        }
        // Khi ẩn, danh sách rỗng chưa nói được lịch có còn hay không.
        if (visible) state = validate(state)
    }

    private fun invalidate() {
        // Chỉ ngắt bước chuẩn bị. Không đóng kênh ghi sổ khi đổi màn hình.
        job?.cancel(state.stage != RUNNING || preparing != null)
        preparing = null
        job = null
        state = state.copy(turn = state.turn.copy(revision = state.turn.revision + 1), result = null, choices = emptyList())
    }

    /** Mở lại theo ID do app giữ. Không phát lại lời khen hoặc tự chạy nháp cũ. */
    @Synchronized public fun restore(expected: Turn, draft: Draft? = null) {
        val history = checkNotNull(durable)
        if (state.stage != EMPTY) return
        start = clock.snapshot()
        started = true
        state = Card(expected, UNKNOWN, "Tớ đang kiểm tra lại lịch…", draft = draft)
        launch {
            val found = history.lookup(expected)
            val current = when {
                found == null || !found.sameIds(expected) -> null
                found.revision < expected.revision && found.outcome.definitelyUnwritten ->
                    history.runOnce(expected) { Outcome.Failed("Lần duyệt mới chưa bắt đầu") }
                else -> found
            }
            synchronized(this) {
                if (current == null) finish(Outcome.Unknown) else show(current, celebrate = false)
            }
        }
    }

    private fun SkillResult.sameIds(expected: Turn): Boolean =
        turnId == expected.turnId && taskId == expected.taskId

    private fun SkillResult.matches(expected: Turn): Boolean = sameIds(expected) && revision == expected.revision

    // Sổ có thể đi trước thẻ, hoặc giữ lần ghi cũ chưa rõ. Nháp chỉ đúng cho bản đã lưu.
    private fun show(result: SkillResult, celebrate: Boolean) {
        val same = result.matches(state.turn)
        if (!same) {
            require(result.sameIds(state.turn))
            state = Card(state.turn.copy(revision = result.revision), UNKNOWN, "")
        }
        finish(result.outcome, celebrate && same)
    }

    @Synchronized public fun send(text: String) {
        if (!visible || state.stage != EMPTY) return
        start = clock.snapshot()
        route(text)
    }

    @Synchronized public fun edit(expected: Turn, text: String) {
        if (!visible || expected != state.turn || state.stage !in setOf(ASK, DRAFT, FAILED, THINKING)) return
        invalidate()
        route(text)
    }

    private fun route(text: String) {
        routing = true
        val input = state.copy(stage = THINKING, text = "Tớ đang nghĩ…", source = text, result = null,
            canChangeDirection = false)
        val targets = focus
        val machine = device
        state = input
        launch {
            val available = registry { Outcome.Cancelled }.available(machine)
            val answer = input.resolve(router, reader, available, targets, start)
            synchronized(this) {
                if (state === input) state = validate(answer)
            }
        }
    }

    private val Card.awaitingReview get() = stage == DRAFT || stage == ASK && canChangeDirection

    private fun validate(card: Card): Card {
        if (!card.awaitingReview) return card
        val draft = card.draft ?: return card
        if (draft.original != null && focus.singleOrNull() != draft.original)
            return card.ask("Lịch đang xem đã đổi. Cậu chọn lại nhé?")
        // Lần sửa bị từ chối không thay mốc của lần sửa tiếp theo.
        timeProblem(draft)?.let { return card.ask(it.question).copy(draft = state.draft) }
        return card
    }

    private fun timeProblem(draft: Draft): Outcome.NeedsInput? {
        val at = draft.at.toInstant()
        val reason = when {
            at <= clock.snapshot().instant -> "Giờ này đã qua"
            at > latest -> "Giờ này quá xa"
            else -> return null
        }
        return Outcome.NeedsInput("$reason. Cậu chọn giờ khác nhé?", draft.preview())
    }

    @Synchronized public fun direction(expected: Turn, later: Boolean) {
        val draft = state.draft ?: return
        val old = draft.previous ?: return
        if (!visible || state.turn != expected || !state.canChangeDirection || state.stage !in setOf(DRAFT, ASK)) return
        val minutes = kotlin.math.abs(Duration.between(old, draft.at).toMinutes())
        val update = skills.single { it.id == "reminder.update" }
        invalidate()
        state = validate(state.shift(draft, old, if (later) minutes else -minutes, false, update))
    }

    @Synchronized public fun retry(expected: Turn) {
        if (!visible || state.turn != expected || state.stage != FAILED) return
        val draft = state.draft
        invalidate()
        when {
            draft == null && state.source.isEmpty() -> state = state.ask("Cậu nhắc lại nội dung và giờ nhé?")
            routing || draft == null -> route(state.source)
            else -> state = validate(state.review(draft))
        }
    }

    private fun registry(handler: (Execution) -> Outcome): SkillRegistry = SkillRegistry(durable).also { registry ->
        for (definition in skills) registry.register(definition, handler = handler)
    }

    @Synchronized public fun approve(expected: Turn) {
        if (!visible || state.turn != expected || state.stage != DRAFT) return
        state = validate(state)
        if (state.stage != DRAFT) return
        val draft = checkNotNull(state.draft)
        val pending = state.copy(stage = RUNNING, text = "Tớ đang đặt lịch…", result = null)
        routing = false
        state = pending
        launch {
            val outcome = execute(pending, draft)
            synchronized(this) {
                if (state === pending) finish(outcome)
            }
        }
    }

    private fun execute(pending: Card, draft: Draft): Outcome {
        timeProblem(draft)?.let { return it }
        val turn = pending.turn
        val registry = registry { execution ->
            synchronized(this) {
                if (state !== pending) return@registry Outcome.Cancelled
                preparing = Thread.currentThread()
            }
            val write = try {
                schedule.prepare(turn, draft)
            } finally {
                synchronized(this) { if (preparing === Thread.currentThread()) preparing = null }
            }
            execution.effect {
                // Hủy và bắt đầu ghi tranh cùng một khóa ngắn. Không giữ khóa khi gọi lịch.
                synchronized(this) {
                    if (state !== pending || !visible) return@effect Outcome.Cancelled
                    timeProblem(draft)?.let { return@effect it }
                    started = true
                }
                try {
                    checkedOutcome(write(), draft)
                } catch (_: InterruptedException) {
                    Thread.currentThread().interrupt()
                    Outcome.Unknown
                } catch (_: Exception) {
                    Outcome.Unknown
                }
            }
        }
        val gate = PolicyGate(registry) { _, _ ->
            synchronized(this) {
                val valid = state === pending && visible &&
                    (draft.original == null || focus.singleOrNull() == draft.original)
                val target = draft.original?.let { Target(it.id, it.revision, draft.preview()) }
                device.copy(command = device.command && valid, revision = state.turn.revision, target = target)
            }
        }
        val decision = gate.decide(turn, draft.call)
        return when (val allowed = if (decision is Decision.NeedConfirmation) gate.confirm(decision) else decision) {
            is Decision.Allow -> gate.executor.execute(allowed).outcome
            is Decision.NeedPermission -> Outcome.Failed("Tớ thiếu quyền đặt lịch. Cậu cấp quyền trong Cài đặt nhé")
            is Decision.NeedClarification -> Outcome.NeedsInput(allowed.missing, draft.preview())
            is Decision.Denied -> Outcome.Failed(allowed.reason)
            else -> Outcome.Failed("Cậu mở khóa và duyệt lại nhé")
        }
    }

    @Synchronized public fun cancel(expected: Turn) {
        if (!visible || state.turn != expected) return
        if (started) {
            if ((state.result?.outcome as? Outcome.Running)?.canStop == true) checkStatus(expected, true)
            return
        }
        if (state.stage !in setOf(THINKING, ASK, DRAFT, FAILED, RUNNING)) return
        val preparing = state.stage == RUNNING
        invalidate()
        val cancelled = state.turn
        state = Card(cancelled, CANCELLED, "Tớ đã hủy yêu cầu.")
        val history = durable ?: return
        started = true
        launch {
            // Nếu đang chuẩn bị, giành cùng chỗ trong sổ. Lượt còn dở phải tra đúng bản đó.
            val previous = if (preparing) history.runOnce(expected) { Outcome.Cancelled } else null
            val result = if (previous != null && !previous.outcome.definitelyUnwritten) previous
                else history.runOnce(cancelled) { Outcome.Cancelled }
            synchronized(this) {
                state = state.copy(turn = cancelled.copy(revision = result.revision))
                finish(result.outcome, celebrate = false)
            }
        }
    }

    /** Chỉ đọc kết quả từ bên giữ lịch. Mỗi lần tra phải khớp cả hai ID và phiên bản. */
    @Synchronized public fun checkStatus(expected: Turn, stop: Boolean = false) {
        if (!visible || state.turn != expected || !started || job != null) return
        val running = state.result?.outcome as? Outcome.Running
        if (running == null && state.stage != UNKNOWN || stop && running?.canStop != true) return
        val draft = state.draft
        launch {
            val history = durable
            val current = history?.lookup(expected)
            if (current != null && !current.sameIds(expected)) return@launch
            val resolved = when {
                // Không gửi lệnh dừng cho bản khác, cũng không dùng phản hồi cũ để chốt bản mới.
                current != null && (current.revision > expected.revision ||
                    current.revision < expected.revision && !current.outcome.definitelyUnwritten) -> current
                current != null && current.matches(expected) &&
                    current.outcome != Outcome.Unknown && current.outcome !is Outcome.Running -> current
                else -> {
                    val result = if (stop) schedule.stop(expected) else schedule.lookup(expected)
                    if (!result.matches(expected)) return@launch
                    val checked = result.copy(outcome = checkedOutcome(result.outcome, draft))
                    when {
                        history == null -> checked
                        current == null || current.revision < expected.revision -> {
                            val saved = history.runOnce(expected) { checked.outcome }
                            if (saved != checked) return@launch
                            saved
                        }
                        else -> history.reconcile(checked)
                    }
                }
            }
            synchronized(this) {
                if (state.turn == expected && resolved.sameIds(expected)) show(resolved, celebrate = true)
            }
        }
    }

    private fun checkedOutcome(outcome: Outcome, draft: Draft?): Outcome {
        if (outcome !is Outcome.Succeeded) return outcome
        val scheduled = outcome.evidence as? Evidence.Scheduled ?: return Outcome.Unknown
        return if (draft == null || scheduled.triggerAt.isEqual(draft.at)) outcome else Outcome.Unknown
    }

    private fun finish(answer: Outcome, celebrate: Boolean = true) {
        val turn = state.turn
        val draft = state.draft
        val outcome = checkedOutcome(answer, draft)
        val card = state.copy(result = SkillResult(turn.turnId, turn.taskId, turn.revision, outcome))
        started = outcome is Outcome.Running || outcome == Outcome.Unknown
        state = when (outcome) {
            is Outcome.Succeeded -> {
                val scheduled = outcome.evidence as Evidence.Scheduled
                if (celebrate) cue = PetCue("tie_bell", "happy", null, Priority.TASK_FEEDBACK, Interrupt.HIGHER_PRIORITY)
                val precision = if (scheduled.precision == Precision.EXACT) "đúng giờ" else "có thể trễ"
                card.copy(stage = DONE, text = "Tớ đã đặt lịch lúc ${(draft?.at ?: scheduled.triggerAt).display()} ($precision).")
            }
            is Outcome.HandedOff -> card.copy(stage = HANDED_OFF, text = "Tớ đã chuyển sang ${outcome.destination}.")
            is Outcome.Running -> card.copy(stage = RUNNING, text = "Tớ đang chờ lịch trả lời.")
            is Outcome.Failed -> card.fail(outcome.reason)
            Outcome.Cancelled -> card.copy(stage = CANCELLED, text = "Lịch đã dừng.")
            Outcome.Unknown -> card.copy(stage = UNKNOWN, text = "Tớ chưa rõ kết quả. Cậu kiểm tra lại nhé.")
            is Outcome.NeedsInput -> card.ask(outcome.question)
            is Outcome.NeedsConsent -> if (draft == null) {
                card.ask("Cậu nhắc lại nội dung cần duyệt nhé?")
            } else card.copy(
                turn = turn.copy(revision = turn.revision + 1), stage = DRAFT, result = null,
                text = "${draft.preview()}. ${outcome.question}"
            )
        }
    }

    private fun launch(block: () -> Unit) {
        val expected = state.turn
        lateinit var task: FutureTask<Unit>
        task = TurnJob {
            try {
                block()
            } catch (error: Throwable) {
                if (error is InterruptedException) Thread.currentThread().interrupt()
                synchronized(this) {
                    if (job === task && state.turn == expected) {
                        if (started) finish(Outcome.Unknown) else state = state.fail("Tớ chưa xử lý được yêu cầu")
                    }
                }
                if (error is Error) throw error
            } finally {
                synchronized(this) { if (job === task) job = null }
                changed()
            }
        }
        job = task
        try {
            worker.execute(task)
        } catch (_: RejectedExecutionException) {
            job = null
            if (started) finish(Outcome.Unknown) else state = state.fail("Tớ đang bận")
        }
    }
}

// Không ai gọi get() trên việc nền. Trả lỗi nghiêm trọng cho luồng chạy sau khi đã cập nhật thẻ.
private class TurnJob(block: () -> Unit) : FutureTask<Unit>(Callable(block)) {
    override fun setException(error: Throwable) {
        super.setException(error)
        if (error is Error) throw error
    }
}
