package vn.rongmay.core.turn

import kotlin.random.Random
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.DeviceState
import vn.rongmay.core.skill.Turn
import vn.rongmay.core.turn.Stage.*

internal class InvariantsTest {
    @Test fun fourPropertiesAcrossSeededTraces() {
        val deep = java.lang.Boolean.getBoolean("dayDu")
        val count = if (deep) 20_000 else 600
        val length = if (deep) 100 else 40
        val coverage = Coverage()
        repeat(count) { Trace(420000 + it, coverage).run(length) }
        println("$count × $length")
        coverage.verify()
    }
}

// Đếm riêng số chuỗi để một thẻ đứng yên nhiều bước không làm tăng độ phủ.
private class Coverage {
    private class Hits(var steps: Int = 0, var traces: Int = 0, var last: Int = -1)
    private val counts = sortedMapOf<String, Hits>()

    fun hit(seed: Int, key: String) {
        val hits = counts.getOrPut(key) { Hits() }
        hits.steps++
        if (hits.last != seed) {
            hits.traces++
            hits.last = seed
        }
    }

    fun verify() {
        for ((key, hits) in counts) println("$key ${hits.steps} lần, ${hits.traces} chuỗi")
        fun requireHits(key: String, minimum: Int = 1) {
            assertTrue((counts[key]?.traces ?: 0) >= minimum, "Cần ít nhất $minimum chuỗi có $key")
        }
        for (stage in Stage.entries) requireHits(stage.name)
        for (kind in listOf("create", "update")) {
            for (stage in listOf(ASK, DRAFT, RUNNING, FAILED, UNKNOWN, DONE, HANDED_OFF)) {
                requireHits("$stage/$kind", if (stage == DONE || stage == UNKNOWN) 20 else 1)
            }
        }
        for (key in listOf("needsInput", "needsConsent", "canStop", "cannotStop", "routerError",
            "clock", "expired", "revision", "empty", "ambiguous", "duringPrepare", "duringWrite",
            "reopened/update", "reopened/stale", "cancelledBeforeWrite", "lookup", "tie_bell")) requireHits(key)
    }
}

private class Trace(private val seed: Int, private val coverage: Coverage) {
    private val random = Random(seed)
    private val f = Fixture()
    private val first = f.card.turn
    private var machine = READY
    private var open = true
    private var saved = SAVED
    private var focus = listOf(saved)
    private var held: Draft? = null
    private var cancelledAt: Int? = null
    private var rewarded = false
    private var hadDraft = false
    private var checks = 0
    private var step = 0
    private var event = 0

    private fun hit(key: String) = coverage.hit(seed, key)
    private fun trace() = "seed=$seed step=$step event=$event stage=${f.card.stage}"

    fun run(length: Int) {
        f.focus(saved)
        f.time.shift = Reading.Shift(15, random.nextBoolean())
        f.router.hook = { if (random.nextInt(12) == 0) error("Bộ hiểu lệnh bận") }
        f.schedule.prepareHook = ::prepare
        f.schedule.effectHook = ::write
        observe()
        if (random.nextInt(40) == 0) f.router.response = IntentProposal.Chat("Chào cậu!")
        f.send(if (random.nextInt(5) < 3) SHIFT else SAMPLE)
        observe()
        repeat(length) {
            step = it
            val before = f.card
            event = random.nextInt(100)
            val expected = if (random.nextInt(6) == 0) first else before.turn
            when {
                before.stage == HIDDEN && event < 75 -> {
                    if (random.nextInt(4) == 0) changeFocus()
                    environment(READY, true)
                }
                event < 5 -> hide()
                event < 10 -> changeFocus()
                event < 14 -> advance()
                event < 18 -> environment(machine.copy(permissions =
                    if (machine.permissions.isEmpty()) READY.permissions else emptySet()), open)
                event < 22 -> cancel(expected)
                event < 27 -> f.turn.edit(expected, if (random.nextBoolean()) SAMPLE else SHIFT)
                event < 31 -> f.turn.retry(expected)
                event < 35 -> f.turn.approve(expected)
                event < 39 -> f.turn.direction(expected, random.nextBoolean())
                f.queue.tasks.isNotEmpty() -> f.queue.step()
                before.stage == DRAFT -> f.turn.approve(expected)
                before.stage == FAILED -> f.turn.retry(expected)
                before.stage == ASK && before.canChangeDirection -> f.turn.direction(expected, random.nextBoolean())
                before.stage == ASK -> f.turn.edit(expected, if (event < 80) SHIFT else SAMPLE)
                before.stage == RUNNING || before.stage == UNKNOWN -> lookup(expected)
                else -> f.turn.checkStatus(expected)
            }
            observe()
        }
        while (f.queue.tasks.isNotEmpty()) {
            f.queue.step()
            observe()
        }
        environment(READY, true)
        observe()
    }

    private fun environment(next: DeviceState, panel: Boolean) {
        machine = next
        open = panel
        f.turn.environment(next, panel, if (next.locked) emptyList() else focus)
        if (open && !machine.locked && focus.isEmpty()) hit("empty")
    }

    private fun hide(duringWrite: Boolean = false) {
        val card = f.card
        if (card.stage == DRAFT || card.stage == RUNNING && card.result == null && !duringWrite)
            held = checkNotNull(card.draft)
        if (random.nextBoolean()) environment(machine.copy(locked = true), open)
        else environment(machine, false)
    }

    private fun changeFocus() {
        focus = when (random.nextInt(4)) {
            0 -> emptyList()
            1 -> {
                hit("ambiguous")
                listOf(saved, saved.copy(id = "hai"))
            }
            2 -> {
                hit("revision")
                saved = saved.copy(revision = saved.revision + 1, at = saved.at.plusMinutes(5))
                listOf(saved)
            }
            else -> listOf(saved)
        }
        environment(machine, open)
    }

    private fun advance() {
        hit("clock")
        f.clock.instant = f.clock.instant.plusSeconds(if (random.nextBoolean()) 600 else 24 * 3600L)
    }

    private fun cancel(expected: Turn) {
        val card = f.card
        if (card.stage in listOf(THINKING, ASK, DRAFT, FAILED, RUNNING) &&
            expected == card.turn && card.result?.outcome !is Outcome.Running) {
            cancelledAt = f.schedule.attempts.size
            hit("cancelledBeforeWrite")
        }
        f.turn.cancel(expected)
    }

    private fun prepare() {
        when (random.nextInt(24)) {
            0 -> cancel(f.card.turn)
            1 -> hide()
            2 -> f.clock.instant = f.card.draft!!.at.toInstant()
            3 -> changeFocus()
            4 -> environment(machine.copy(permissions = emptySet()), open)
            else -> return
        }
        // Hàng đợi giả chạy cả thao tác hủy trên luồng kiểm thử.
        Thread.interrupted()
        hit("duringPrepare")
    }

    private fun write() {
        val (turn, draft) = f.schedule.attempts.last()
        assertTrue(f.writes.isEmpty() && f.card.turn == turn && f.card.draft == draft, trace())
        assertTrue(open && !machine.locked && machine.permissions == READY.permissions, trace())
        assertTrue(draft.at.toInstant() > f.clock.instant, trace())
        assertTrue(draft.original == null || draft.original == focus.singleOrNull(), trace())
        when (random.nextInt(6)) {
            0 -> { hit("duringWrite"); f.turn.cancel(f.card.turn) }
            1 -> { hit("duringWrite"); hide(duringWrite = true) }
        }
        f.schedule.answer = when (random.nextInt(12)) {
            0 -> Outcome.Failed("Chưa ghi lịch")
            1, 2 -> Outcome.Running(random.nextBoolean())
            3 -> Outcome.HandedOff("Đồng hồ")
            4 -> Outcome.NeedsInput("Cậu chọn giờ nhé?", TITLE)
            5 -> Outcome.NeedsConsent("Cậu duyệt lại nhé?", TITLE)
            6, 7, 8 -> Outcome.Unknown
            else -> null
        }
        if (f.schedule.answer == Outcome.Unknown && random.nextBoolean()) f.writes.add(draft)
    }

    private fun lookup(expected: Turn) {
        val answer = when {
            f.writes.isNotEmpty() -> success(f.writes.single().at)
            random.nextBoolean() -> Outcome.Unknown
            else -> Outcome.Failed("Chưa ghi lịch")
        }
        f.schedule.checked = expected.result(answer)
        f.turn.checkStatus(f.card.turn)
    }

    private fun observe() {
        val card = f.card
        hit(card.stage.name)
        val draft = card.draft
        if (draft != null) hit("${card.stage}/${if (draft.original == null) "create" else "update"}")
        when (val outcome = card.result?.outcome) {
            is Outcome.NeedsInput -> hit(if (outcome.question.startsWith("Giờ này đã qua")) "expired" else "needsInput")
            is Outcome.Running -> hit(if (outcome.canStop) "canStop" else "cannotStop")
            else -> Unit
        }
        if (card.stage == FAILED && card.text.startsWith("Tớ chưa xử lý")) hit("routerError")
        if (card.stage == DRAFT && card.text.endsWith("Cậu duyệt lại nhé?")) hit("needsConsent")
        if (f.schedule.checks > checks) {
            checks = f.schedule.checks
            hit("lookup")
        }
        check(f.writes.size <= 1) { trace() }
        if (card.stage == DONE) {
            check(draft != null && f.writes.singleOrNull() == draft && card.result == card.turn.result(success(draft.at))) { trace() }
        }
        if (card.stage == HIDDEN) {
            check(draft == null && card.result == null && card.source.isEmpty() && card.buttons.isEmpty()) { trace() }
        } else {
            if (hadDraft && cancelledAt == null) check(draft != null) { trace() }
            hadDraft = hadDraft || draft != null
            held?.let {
                check(draft == it) { trace() }
                val valid = it.at.toInstant() > f.clock.instant &&
                    (it.original == null || it.original == focus.singleOrNull())
                if (valid) {
                    check(card.stage == DRAFT && Button.APPROVE in card.buttons - card.disabled) { trace() }
                    if (it.original != null) hit("reopened/update")
                } else {
                    check(card.stage == ASK && Button.APPROVE in card.disabled) { trace() }
                    hit("reopened/stale")
                }
                held = null
            }
        }
        if (cancelledAt != null) {
            check(f.schedule.attempts.size == cancelledAt) { trace() }
            check(card.stage == HIDDEN || card.stage == CANCELLED) { trace() }
        }
        if (f.turn.takeCue()?.signal == "tie_bell") {
            check(card.stage == DONE && !rewarded) { trace() }
            rewarded = true
            hit("tie_bell")
        }
        check(rewarded || card.stage != DONE) { trace() }
        check(card.turn.turnId == first.turnId && card.turn.taskId == first.taskId) { trace() }
    }
}
