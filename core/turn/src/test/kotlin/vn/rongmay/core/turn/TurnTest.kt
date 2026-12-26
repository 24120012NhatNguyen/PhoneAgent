package vn.rongmay.core.turn

import kotlin.test.*
import vn.rongmay.core.contract.*

internal class TurnTest {
    @Test fun onlyANewEditCanBindTheCurrentUniqueRevision() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        f.turn.direction(f.card.turn, true)
        val old = f.card.turn
        val current = SAVED.copy(revision = 9, title = "Đọc sách", at = TOMORROW.plusHours(1))
        f.focus(current)
        assertEquals(Stage.ASK, f.card.stage)
        f.turn.approve(old)
        f.turn.edit(f.card.turn, SHIFT)
        f.drain()
        assertEquals(current, f.card.draft?.original)
        assertContains(f.card.text, "Đọc sách · 20 giờ → 20 giờ 15")
        f.turn.direction(f.card.turn, true)
        f.turn.approve(old)
        f.drain()
        assertTrue(f.schedule.attempts.isEmpty())
        f.approve()
        assertEquals(current, f.writes.single().original)
        assertEquals(current.at.plusMinutes(15), f.writes.single().at)
    }

    @Test fun rejectedShiftDoesNotMoveTheBaseForTheNextEdit() {
        for (creating in listOf(false, true)) {
            val f = Fixture()
            f.focus(SAVED)
            f.clock.instant = TOMORROW.minusMinutes(10).toInstant()
            if (creating) f.send()
            f.router.delta = -15
            f.time.shift = Reading.Shift(-15, false)
            if (creating) f.turn.edit(f.card.turn, EARLY) else f.turn.send(EARLY)
            f.drain()
            assertEquals(Stage.ASK, f.card.stage)
            f.router.delta = -5
            f.time.shift = Reading.Shift(-5, false)
            f.turn.edit(f.card.turn, EARLY)
            f.drain()
            assertEquals(TOMORROW.minusMinutes(5), f.card.draft?.at)
            f.approve()
            assertEquals(if (creating) null else SAVED, f.writes.single().original)
        }
    }

    @Test fun sampleWaitsForEvidence() {
        val f = Fixture()
        f.turn.send(SAMPLE)
        assertEquals(Stage.THINKING, f.card.stage)
        f.drain()
        assertEquals(Stage.DRAFT, f.card.stage)
        assertEquals(TOMORROW, f.card.draft?.at)
        assertTrue(f.writes.isEmpty())
        f.turn.approve(f.card.turn)
        assertEquals(Stage.RUNNING, f.card.stage)
        assertNull(f.turn.takeCue())
        f.drain()
        assertEquals(Stage.DONE, f.card.stage)
        assertEquals("tie_bell", f.turn.takeCue()?.signal)
        assertNull(f.turn.takeCue())
    }

    @Test fun startClockAndIdsBelongToOneTurn() {
        val f = Fixture()
        f.turn.send(SAMPLE)
        f.clock.instant = START.instant.plusSeconds(9 * 3600)
        f.drain()
        assertEquals(START, f.time.captured)
        val other = Fixture().also { it.send() }
        assertNotEquals(f.card.turn.turnId, other.card.turn.turnId)
        assertNotEquals(f.card.turn.taskId, other.card.turn.taskId)
        f.turn.approve(other.card.turn)
        f.drain()
        assertTrue(f.schedule.attempts.isEmpty())
    }

    @Test fun updateBindsUniqueVersionAllowsChangingDirectionAndCancelKeepsOldTime() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        assertEquals("reminder", f.router.context)
        assertEquals(Stage.ASK, f.card.stage)
        assertContains(f.card.disabled, Button.APPROVE)
        assertContains(f.card.text, "19 giờ → 19 giờ 15, ngày 26/12")
        val ambiguous = f.card.turn
        f.approve()
        assertTrue(f.writes.isEmpty())
        f.turn.direction(ambiguous, later = true)
        val later = f.card.turn
        assertEquals(TOMORROW.plusMinutes(15), f.card.draft?.at)
        f.turn.direction(later, later = false)
        assertContains(f.card.text, "19 giờ → 18 giờ 45")
        f.turn.approve(later)
        f.drain()
        assertTrue(f.writes.isEmpty())
        f.turn.cancel(f.card.turn)
        assertEquals(Stage.CANCELLED, f.card.stage)
        assertTrue(f.writes.isEmpty())
        assertEquals(TOMORROW, SAVED.at)
    }

    @Test fun shiftExistingOnceEvenAfterFailureAndRetry() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        f.turn.direction(f.card.turn, later = true)
        val original = f.card.turn
        f.schedule.answer = Outcome.Failed("Thiếu quyền thông báo")
        f.approve()
        assertEquals(Stage.FAILED, f.card.stage)
        assertContains(f.card.text, "Thiếu quyền")
        assertNull(f.turn.takeCue())
        f.turn.retry(original)
        f.turn.approve(original)
        f.drain()
        assertEquals(1, f.schedule.attempts.size)
        f.schedule.answer = null
        f.approve()
        repeat(3) { f.approve(); f.turn.checkStatus(f.card.turn); f.turn.retry(f.card.turn) }
        f.drain()
        assertEquals(SAVED, f.writes.single().original)
        assertEquals(TOMORROW.plusMinutes(15), f.writes.single().at)
        for ((turn, draft) in f.schedule.attempts) {
            assertEquals(original.turnId, turn.turnId)
            assertEquals(original.taskId, turn.taskId)
            assertEquals(f.writes.single(), draft)
        }
        assertEquals("tie_bell", f.turn.takeCue()?.signal)
        assertEquals(0, f.schedule.checks)
    }

    @Test fun editDraftChangesOnlyDraftAndInvalidatesFirstApproval() {
        val f = Fixture()
        f.send()
        val first = f.card.turn
        f.turn.edit(first, SHIFT)
        f.drain()
        assertEquals(Stage.ASK, f.card.stage)
        f.turn.direction(f.card.turn, later = true)
        f.turn.approve(first)
        f.drain()
        assertTrue(f.schedule.attempts.isEmpty())
        f.approve()
        assertEquals("reminder.create", f.writes.single().call.skill)
        assertNull(f.writes.single().original)
        assertEquals(TOMORROW.plusMinutes(15), f.writes.single().at)
    }

    @Test fun changedDeletedOrAmbiguousFocusCannotReceiveWrite() {
        val two = listOf(SAVED, SAVED.copy(id = "khác"))
        for (items in listOf(two, emptyList(), listOf(SAVED.copy(revision = 9)), listOf(SAVED.copy(id = "khác")))) {
            val f = Fixture()
            f.focus(SAVED)
            f.send(SHIFT)
            f.turn.direction(f.card.turn, true)
            val expected = f.card.turn
            f.focus(*items.toTypedArray())
            f.turn.approve(expected)
            f.drain()
            assertEquals(Stage.ASK, f.card.stage)
            assertTrue(f.writes.isEmpty())
        }
        for (items in listOf(two, emptyList())) {
            val f = Fixture()
            f.focus(*items.toTypedArray())
            f.send(SHIFT)
            assertEquals(Stage.ASK, f.card.stage)
            assertNull(f.card.draft)
        }
    }

    @Test fun noGuessForInvalidTimeDirectionOrUnits() {
        val reads = listOf(Reading.Shift(-15, false), Reading.Shift(0, false),
            Reading.Shift(5, false), Reading.Ask("Cậu nói lại số phút nhé?"), Reading.At(TOMORROW))
        for (read in reads) {
            val f = Fixture()
            f.time.shift = read
            f.focus(SAVED)
            f.send(SHIFT)
            f.approve()
            assertEquals(Stage.ASK, f.card.stage)
            assertTrue(f.writes.isEmpty())
        }
        val f = Fixture(latest = TOMORROW.toInstant())
        f.focus(SAVED)
        f.time.shift = Reading.Shift(15, false)
        f.send(SHIFT)
        f.approve()
        assertEquals(Stage.ASK, f.card.stage)
        f.clock.instant = TOMORROW.toInstant()
        f.turn.direction(f.card.turn, false)
        f.approve()
        assertEquals(Stage.ASK, f.card.stage)
        assertTrue(f.writes.isEmpty())
    }

    @Test fun unknownMustReconcileMatchingIdsBeforeRetryOrReward() {
        val f = Fixture()
        f.schedule.answer = Outcome.Unknown
        f.send()
        val turn = f.card.turn
        f.approve()
        val done = turn.result(success(TOMORROW))
        for (old in listOf(done.copy(taskId = "khác"), done.copy(turnId = "khác"), done.copy(revision = 2),
            turn.result(success(TOMORROW.plusDays(1))), turn.result(Outcome.Unknown))) {
            f.schedule.checked = old
            f.turn.checkStatus(turn)
            f.turn.checkStatus(turn)
            f.drain()
            f.turn.retry(turn)
            f.approve()
            assertEquals(Stage.UNKNOWN, f.card.stage)
            assertContains(f.card.disabled, Button.RETRY)
            assertNull(f.turn.takeCue())
            assertEquals(1, f.schedule.attempts.size)
        }
        assertEquals(5, f.schedule.checks)
        f.schedule.checked = done
        f.turn.checkStatus(turn)
        f.drain()
        assertEquals(Stage.DONE, f.card.stage)
        assertEquals(done, f.card.result)
        assertEquals("tie_bell", f.turn.takeCue()?.signal)
        f.turn.checkStatus(turn)
        f.drain()
        assertNull(f.turn.takeCue())
    }

    @Test fun noRetryUntilScheduleConfirmsAbsence() {
        val f = Fixture()
        f.send()
        f.schedule.answer = Outcome.Unknown
        f.approve()
        val original = f.card.turn
        f.schedule.checked = original.result(Outcome.Failed("Chưa có lịch"))
        f.turn.checkStatus(original)
        f.drain()
        f.turn.retry(original)
        f.schedule.answer = null
        f.approve()
        assertEquals(Stage.DONE, f.card.stage)
        assertEquals(original.taskId, f.card.turn.taskId)
        assertEquals(1, f.writes.size)
    }

    @Test fun handOffRunningFailureAndQuestionsNeverReward() {
        val cases = mapOf(
            Outcome.HandedOff("Đồng hồ") to Stage.HANDED_OFF, Outcome.Running(false) to Stage.RUNNING,
            Outcome.NeedsInput("Cậu chọn giờ nhé?", TITLE) to Stage.ASK,
            Outcome.NeedsConsent("Cậu duyệt nhé?", TITLE) to Stage.DRAFT,
            Outcome.Cancelled to Stage.CANCELLED, Outcome.Failed("Đã trễ giờ") to Stage.FAILED,
            success(TOMORROW.minusHours(1)) to Stage.UNKNOWN,
            Outcome.Succeeded(Evidence.Receipt("khác"), NextAction.VIEW) to Stage.UNKNOWN
        )
        for ((answer, stage) in cases) {
            val f = Fixture()
            f.send()
            f.schedule.answer = answer
            f.approve()
            assertEquals(stage, f.card.stage)
            assertNull(f.turn.takeCue())
            assertNotNull(f.card.draft)
            assertTrue(f.card.buttons.isNotEmpty())
            if (answer is Outcome.Running) assertContains(f.card.disabled, Button.STOP)
        }
        val f = Fixture()
        f.send()
        f.schedule.answer = Outcome.Running(true)
        f.approve()
        f.turn.cancel(f.card.turn)
        f.drain()
        assertEquals(Stage.CANCELLED, f.card.stage)
        assertEquals("Lịch đã dừng.", f.card.text)
        assertEquals(setOf(Button.DISMISS), f.card.buttons)
    }

    @Test fun nonCallsAndMalformedInputStayInert() {
        for (proposal in listOf(IntentProposal.Chat("Chào cậu!"), IntentProposal.Unsupported("Chưa có"),
            IntentProposal.Clarify("Buổi nào?", listOf("Sáng", "Tối")))) {
            val f = Fixture()
            f.router.response = proposal
            f.send()
            f.approve()
            assertTrue(f.schedule.attempts.isEmpty())
            assertNull(f.turn.takeCue())
            if (proposal is IntentProposal.Clarify) assertEquals(proposal.choices, f.card.choices)
        }
        for (source in listOf("", "x".repeat(50_000))) {
            val f = Fixture()
            f.send(source)
            f.approve()
            assertEquals(Stage.ASK, f.card.stage)
        }
    }

    @Test fun directionChangesTheApprovedCallAndPreviewTogether() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        f.turn.direction(f.card.turn, false)
        f.approve()
        val draft = f.writes.single()
        assertEquals(TOMORROW.minusMinutes(15), draft.at)
        val args = (draft.call.args["change"] as Argument.Group).fields
        assertEquals(Argument.Integer(-15), args["deltaMinutes"])
    }

    @Test fun cannotCompoundAnUnansweredDirectionOrUndoAnEditByRetry() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        f.turn.edit(f.card.turn, SHIFT)
        f.drain()
        assertEquals(TOMORROW.plusMinutes(15), f.card.draft?.at)
        f.turn.direction(f.card.turn, true)
        f.router.hook = { error("Bộ hiểu lệnh đang bận") }
        f.turn.edit(f.card.turn, SAMPLE)
        f.drain()
        assertEquals(Stage.FAILED, f.card.stage)
        f.router.hook = {}
        f.turn.retry(f.card.turn)
        f.drain()
        assertEquals(TOMORROW, f.card.draft?.at)
        assertNull(f.card.draft?.original)
    }

    @Test fun oldApprovalIsInvalidAfterClosingOrReceivingNewConsentRequest() {
        val f = Fixture()
        f.send()
        val old = f.card.turn
        f.turn.environment(READY, false, emptyList())
        f.focus()
        f.turn.approve(old)
        f.drain()
        assertTrue(f.schedule.attempts.isEmpty())
        val before = f.card.turn
        f.schedule.answer = Outcome.NeedsConsent("Cậu duyệt lại nhé?", TITLE)
        f.approve()
        f.turn.approve(before)
        f.drain()
        assertEquals(1, f.schedule.attempts.size)
    }

    @Test fun completeConversationUsesSavedIdentityAndCanCancelBeforeRescheduling() {
        val createTurn = Fixture()
        createTurn.send()
        createTurn.approve()
        val savedCard = createTurn.card
        val result = assertIs<Outcome.Succeeded>(savedCard.result?.outcome)
        val at = assertIs<Evidence.Scheduled>(result.evidence).triggerAt
        val target = Reminder(savedCard.turn.taskId, savedCard.turn.revision, savedCard.draft!!.title, at)

        val change = Fixture()
        change.focus(target)
        change.send(SHIFT)
        change.turn.direction(change.card.turn, true)
        assertEquals(target, change.card.draft?.original)
        assertContains(change.card.text, "19 giờ → 19 giờ 15, ngày 26/12")
        change.turn.approve(change.card.turn)
        change.turn.cancel(change.card.turn)
        change.drain()
        assertEquals(Stage.CANCELLED, change.card.stage)
        assertEquals(TOMORROW, createTurn.writes.single().at)
        assertTrue(change.schedule.attempts.isEmpty())
        assertNull(change.turn.takeCue())
    }

    @Test fun clarifyingByTextReplacesAnUnconfirmedShift() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        f.router.delta = -10
        f.time.shift = Reading.Shift(-10, false)
        f.turn.edit(f.card.turn, EARLY)
        f.drain()
        assertEquals(Stage.DRAFT, f.card.stage)
        f.approve()
        assertEquals(TOMORROW.minusMinutes(10), f.writes.single().at)
    }

    @Test fun staleReconciliationFromPriorRevisionDoesNotFinishRetry() {
        val f = Fixture()
        f.send()
        f.schedule.answer = Outcome.Unknown
        f.approve()
        val old = f.card.turn
        f.schedule.checked = old.result(Outcome.Failed("Chưa ghi lịch"))
        f.turn.checkStatus(old)
        f.drain()
        f.turn.retry(old)
        f.approve()
        f.schedule.checked = old.result(success(TOMORROW))
        f.turn.checkStatus(f.card.turn)
        f.drain()
        assertEquals(Stage.UNKNOWN, f.card.stage)
        assertNull(f.turn.takeCue())
    }
}
