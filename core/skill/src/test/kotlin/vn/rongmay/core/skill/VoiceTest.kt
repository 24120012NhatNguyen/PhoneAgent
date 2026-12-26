package vn.rongmay.core.skill

import java.util.concurrent.*
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class VoiceTest {
    private val f = Fixture(definition(Risk.TIMER))

    @Test fun wakeOnlyAmbiguousExpiredOrRevokedNeverRun() {
        f.state = ready.copy(command = false)
        assertIs<Denied>(f.decide(voice))
        assertIs<Denied>(f.gate.decide(voice, IntentProposal.Chat("Lượm ơi")))
        f.state = ready.copy(listeningSessionId = null)
        assertIs<Denied>(f.decide(voice))
        f.state = ready.copy(listeningSessionId = "other")
        assertIs<Denied>(f.decide(voice))
        f.state = ready.copy(missing = "15 hay 50 phút?")
        assertEquals("15 hay 50 phút?", assertIs<NeedClarification>(f.decide(voice)).missing)
        f.state = ready.copy(timer = null)
        assertIs<NeedClarification>(f.decide(voice))
        f.state = ready
        assertIs<NeedClarification>(f.gate.decide(voice, f.skill.call(15)))
        val allow = assertIs<Allow>(f.decide(voice))
        f.state = ready.copy(permissions = emptySet())
        assertIs<Outcome.Failed>(f.executor.execute(allow).outcome)
        assertTrue(f.calls.isEmpty())
    }

    @Test fun ninetySecondsOnceAndInclusiveLimits() {
        for (seconds in listOf(1, 90, 900)) {
            val input = Turn("t-$seconds", "job-$seconds", 1, "session")
            f.state = ready.copy(timer = timer.copy(seconds = seconds))
            val allow = assertIs<Allow>(f.gate.decide(input, f.skill.call(seconds)))
            repeat(2) { assertEquals(success, f.executor.execute(allow).outcome) }
        }
        assertEquals(listOf(1, 90, 900).map { f.skill.call(it) }, f.calls.map { it.call })
    }

    @Test fun outsideDirectLimitsNeedsReview() {
        for (plan in listOf(
            timer.copy(seconds = 901), timer.copy(repeating = true), timer.copy(local = false),
            timer.copy(canNotify = false), timer.copy(precise = false), timer.copy(activeCount = 1)
        )) {
            f.state = ready.copy(timer = plan)
            val review = assertIs<NeedConfirmation>(f.gate.decide(voice, f.skill.call(plan.seconds)))
            assertEquals(plan, review.preview.timer)
        }
        f.state = ready.copy(timer = timer.copy(seconds = 0))
        assertIs<NeedClarification>(f.gate.decide(voice, f.skill.call(0)))
        assertTrue(f.calls.isEmpty())
    }

    @Test fun secondTimerAppearingAfterDecisionStopsDirectRun() {
        val allow = assertIs<Allow>(f.decide(voice))
        f.state = ready.copy(timer = timer.copy(activeCount = 1))
        assertIs<Outcome.Failed>(f.executor.execute(allow).outcome)
        assertTrue(f.calls.isEmpty())
    }

    @Test fun cancelOnlyUniqueLastTimerOfCurrentSession() {
        val cancel = definition(Risk.TIMER, "timer.cancel", emptyMap())
        val start = assertIs<Allow>(f.decide(voice.copy(turnId = "start", taskId = "timer-90")))
        val created = f.executor.execute(start)
        assertEquals(success, created.outcome)
        val last = SessionTimer("session", Target(created.taskId, created.revision, "90 giây"))
        val calls = mutableListOf<Request>()
        f.registry.register(cancel, cancelTimer = true) { calls += it.request; success }
        fun decide() = f.gate.decide(voice, cancel.call())
        for (state in listOf(
            ready, ready.copy(lastTimer = last.copy(sessionId = "old")),
            ready.copy(lastTimer = last, listeningSessionId = null),
            ready.copy(lastTimer = last, command = false),
            ready.copy(missing = "Có hai hẹn giờ")
        )) {
            f.state = state
            assertFalse(decide() is Allow)
        }
        f.state = ready.copy(lastTimer = last)
        val allow = assertIs<Allow>(decide())
        repeat(2) { assertEquals(success, f.executor.execute(allow).outcome) }
        assertEquals(last.target, calls.single().target)
        assertFailsWith<IllegalArgumentException> {
            f.registry.register(definition(Risk.REMINDER, "reminder.cancel"), cancelTimer = true) { success }
        }
    }

    @Test fun privatePhotosAndExplicitItemOnly() {
        val photos = Fixture(definition(Risk.LOCAL_DATA))
        photos.state = ready.copy(privateScreen = false)
        assertIs<Denied>(photos.decide(voice))
        assertTrue(photos.registry.available(photos.state).isEmpty())
        val play = Fixture(definition(Risk.PLAY))
        play.state = ready.copy(missing = "Khăn nào?")
        assertIs<NeedClarification>(play.decide(voice))
        play.state = ready.copy(capable = false)
        assertIs<Denied>(play.decide())
    }

    @Test fun confirmedPlanSurvivesFailedCompetingStart() {
        val second = voice.copy(turnId = "next", taskId = "other")
        for (confirmEarly in listOf(false, true)) {
            lateinit var pending: Fixture
            lateinit var review: NeedConfirmation
            lateinit var permit: Allow
            pending = Fixture(definition(Risk.TIMER)) { execution ->
                if (execution.request.turn == voice) {
                    review = assertIs<NeedConfirmation>(pending.decide(second))
                    if (confirmEarly) permit = assertIs<Allow>(pending.gate.confirm(review))
                    Outcome.Failed("Không đặt được hẹn giờ")
                } else execution.effect { success }
            }
            val first = assertIs<Allow>(pending.decide(voice))
            assertIs<Outcome.Failed>(pending.executor.execute(first).outcome)
            if (!confirmEarly) permit = assertIs<Allow>(pending.gate.confirm(review))
            assertEquals(success, pending.executor.execute(permit).outcome)
            assertSame(review.preview, pending.calls.last())
        }
    }

    @Test fun changedPlanStillInvalidatesReviewWhenDirectRunBecomesPossible() {
        f.state = ready.copy(timer = timer.copy(activeCount = 1))
        val review = assertIs<NeedConfirmation>(f.decide(voice))
        f.state = ready
        assertIs<Denied>(f.gate.confirm(review))
        assertTrue(f.calls.isEmpty())
    }

    @Test fun twoSimultaneousStartsCannotBothBypassReview() {
        val pool = Executors.newSingleThreadExecutor()
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val pending = Fixture(definition(Risk.TIMER)) { execution ->
            if (execution.request.turn != voice) return@Fixture success
            entered.countDown()
            check(release.await(5, TimeUnit.SECONDS))
            execution.effect { success }
        }
        val second = Turn("next", "other", 1, "session")
        val firstPermit = assertIs<Allow>(pending.decide(voice))
        val secondPermit = assertIs<Allow>(pending.decide(second))
        try {
            val result = pool.submit<SkillResult> { pending.executor.execute(firstPermit) }
            assertTrue(entered.await(5, TimeUnit.SECONDS))
            assertIs<Outcome.Failed>(pending.executor.execute(secondPermit).outcome)
            assertIs<NeedConfirmation>(pending.decide(second))
            release.countDown()
            assertEquals(success, result.get(5, TimeUnit.SECONDS).outcome)
            assertEquals(1, pending.calls.size)
        } finally {
            release.countDown()
            pool.shutdownNow()
        }
    }
}
