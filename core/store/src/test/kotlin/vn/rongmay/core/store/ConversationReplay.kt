package vn.rongmay.core.store

import java.nio.file.Files
import java.nio.file.Path
import java.time.OffsetDateTime
import kotlin.random.Random
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.*
import vn.rongmay.core.turn.*

internal val extraCuts = listOf("cancel", "checked", "hidden", "locked", "edit", "retry")
private val ready = DeviceState(false, emptySet(), 1, true, true)
private val at = OffsetDateTime.parse("2026-12-26T19:00:00+07:00")
internal val saved = Outcome.Succeeded(Evidence.Scheduled(at, Precision.EXACT), NextAction.VIEW)
private val missing = Outcome.Failed("Chưa có lịch")
internal val reminder = SkillDefinition(
    "reminder.create", mapOf("title" to Parameter.Text(80), "whenText" to Parameter.Text(80)),
    emptyList(), Risk.REMINDER, "always", "always", listOf("Nhắc việc"), emptyList(),
    Reactions("start", "wait", "done", "failed", "idle")
)
internal fun request(text: String) = IntentProposal.Call(reminder, mapOf(
    "title" to Argument.Text(text), "whenText" to Argument.Text("Mai")
))

/** Lịch độc lập với sổ. Mỗi lần gọi ghi thật đều nối thêm một byte, kể cả trùng ID. */
internal class ConversationReplay(private val dir: Path, private val store: LocalStore) : Schedule {
    private val effects = dir.resolve("effects").toFile()
    private var prepareAction: () -> Unit = {}
    private var write: () -> Outcome = { append(dir); saved }
    override fun prepare(turn: Turn, draft: Draft): () -> Outcome {
        prepareAction()
        return write
    }
    override fun lookup(turn: Turn) = SkillResult(turn.turnId, turn.taskId, turn.revision,
        if (effects.length() == 1L) saved else missing)
    override fun stop(turn: Turn) = lookup(turn)

    private val turn = ConversationTurn(
        ClockSnapshot(at.minusDays(1).toInstant(), at.offset, 0),
        IntentRouter { text, _, _ -> request(text) }, TimeReader { _, _, _ -> Reading.At(at) },
        this, listOf(reminder), ready, at.plusYears(1).toInstant(), Runnable::run, durable = StoreHistory(store)
    )
    private val card get() = turn.card
    private val id get() = card.turn

    private fun hide(lock: Boolean) {
        turn.environment(ready.copy(locked = lock), lock, emptyList())
        check(card.stage == Stage.HIDDEN && card.buttons.isEmpty())
        turn.environment(ready, true, emptyList())
    }

    private fun press(button: Button) {
        check(button in card.buttons - card.disabled) { "Nút $button bị khóa ở ${card.stage}" }
        when (button) {
            Button.APPROVE -> turn.approve(id)
            Button.EDIT -> turn.edit(id, "Nháp ${id.revision}")
            Button.CHECK -> turn.checkStatus(id)
            Button.RETRY -> turn.retry(id)
            Button.CANCEL -> turn.cancel(id)
            else -> error("Nút ngoài kịch bản")
        }
        check(!card.busy && effects.length() <= 1L)
        check(card.stage != Stage.DONE || effects.length() == 1L)
    }

    fun play(random: Random, target: String, arm: () -> Unit, point: (String) -> Unit) {
        turn.send("Nhắc việc")
        repeat(random.nextInt(1, 8)) {
            when (random.nextInt(6)) {
                0 -> press(Button.EDIT)
                1 -> hide(false)
                2 -> hide(true)
                3, 4 -> {
                    val lock = random.nextBoolean()
                    prepareAction = {
                        hide(lock)
                        if (random.nextBoolean()) throw InterruptedException()
                    }
                    try {
                        press(Button.APPROVE)
                    } finally {
                        Thread.interrupted() // luồng nền kết thúc
                        prepareAction = {}
                    }
                    check(store.lookup(id.taskId)!!.outcome.definitelyUnwritten) { "Bị ngắt trước ghi" }
                }
                else -> {
                    write = { if (random.nextBoolean()) missing else Outcome.Unknown }
                    press(Button.APPROVE)
                    if (card.stage == Stage.UNKNOWN) press(Button.CHECK)
                    press(Button.RETRY)
                }
            }
            check(card.stage == Stage.DRAFT && effects.length() == 0L)
        }
        val previous = store.lookup(id.taskId)
        val snapshot = if (previous != null && random.nextBoolean()) previous.revision else id.revision
        Files.writeString(dir.resolve("card"), "${id.turnId} ${id.taskId} ${id.revision} $snapshot ${previous != null}")
        when (target) {
            "cancel" -> press(Button.CANCEL)
            "edit" -> press(Button.EDIT)
            "hidden", "locked" -> {
                val lock = target == "locked"
                turn.environment(ready.copy(locked = lock), lock, emptyList())
                check(card.stage == Stage.HIDDEN)
            }
            "checked", "retry" -> {
                write = { Outcome.Unknown }
                press(Button.APPROVE)
                press(Button.CHECK)
                if (target == "retry") press(Button.RETRY)
            }
        }
        if (target in extraCuts) point(target)
        prepareAction = { point("prepare") }
        write = {
            point("enter")
            append(dir)
            point("written")
            saved
        }
        arm()
        point("before")
        press(Button.APPROVE)
        point("after")
    }

    /** Chỉ bấm nút đang bật. Lịch trả kết quả chắc chắn nên không được kẹt ở Kiểm tra lại. */
    fun reopen(expected: Turn, random: Random) {
        turn.restore(expected)
        if (random.nextBoolean()) hide(random.nextBoolean())
        if (card.stage == Stage.UNKNOWN) press(Button.CHECK)
        check(card.stage != Stage.UNKNOWN) { "Kẹt bản ${id.revision}, sổ ${store.lookup(id.taskId)?.revision}" }
        check(card.result == store.lookup(id.taskId) && card.result?.revision == id.revision)
        if (card.stage == Stage.CANCELLED) {
            check(effects.length() == 0L && Button.DISMISS in card.buttons - card.disabled)
            return
        }
        if (card.stage == Stage.FAILED) {
            press(Button.RETRY)
            if (card.stage == Stage.ASK) press(Button.EDIT)
            press(Button.APPROVE)
        }
        check(card.stage == Stage.DONE && effects.length() == 1L && Button.VIEW in card.buttons - card.disabled)
        check(card.result == store.lookup(id.taskId))
        turn.approve(id)
        check(effects.length() == 1L)
    }
}
