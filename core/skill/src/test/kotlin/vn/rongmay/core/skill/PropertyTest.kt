package vn.rongmay.core.skill

import java.util.concurrent.*
import java.util.concurrent.atomic.AtomicInteger
import kotlin.random.Random
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class PropertyTest {
    private val schema = mapOf("value" to Parameter.Integer(0, 2))
    private val cloud = definition(Risk.CLOUD, "cloud.send", schema)
    private val play = definition(Risk.PLAY, "pet.wave", schema)

    private enum class Event { RUN, RETRY, CANCEL, CANCEL_DURING_PREP, LOCK, EXPIRE, STALE_DURING_PREP }

    @Test fun seededDecisionSequences() {
        val worker = Executors.newSingleThreadExecutor()
        try {
            for (seed in 220127..220131) {
                val random = Random(seed)
                repeat(4_000) { index ->
                    val calls = List(random.nextInt(2, 6)) {
                        val skill = if (random.nextBoolean()) cloud else play
                        IntentProposal.Call(skill, mapOf("value" to Argument.Integer(random.nextInt(3))))
                    }
                    val event = Event.entries.random(random)
                    val twoGates = random.nextBoolean()
                    try {
                        runSequence(worker, calls, event, twoGates)
                    } catch (failure: Throwable) {
                        val trace = calls.map { it.skill to it.args }
                        throw AssertionError("Hạt $seed, chuỗi $index, $trace, $event, hai cổng=$twoGates", failure)
                    }
                }
            }
        } finally {
            worker.shutdownNow()
        }
    }

    private fun runSequence(
        worker: ExecutorService, calls: List<IntentProposal.Call>, event: Event, twoGates: Boolean
    ) {
        val registry = SkillRegistry()
        var state = ready
        val first = PolicyGate(registry) { _, _ -> state }
        val last = if (twoGates) PolicyGate(registry) { _, _ -> state } else first
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val writes = AtomicInteger()
        val approved = Request(voice, calls.last())
        fun receipt(call: IntentProposal.Call) =
            Outcome.Succeeded(Evidence.Receipt("${call.skill}:${call.args.getValue("value")}"), NextAction.VIEW)

        fun handle(execution: Execution): Outcome {
            assertEquals(approved, execution.request)
            entered.countDown()
            assertTrue(release.await(5, TimeUnit.SECONDS))
            return execution.effect { request ->
                assertEquals(1, writes.incrementAndGet())
                assertEquals(approved, request)
                receipt(request.call)
            }
        }
        registry.register(cloud, handler = ::handle)
        registry.register(play, handler = ::handle)
        val permits = calls.mapIndexed { index, call ->
            val gate = if (index == calls.lastIndex) last else first
            val decision = gate.decide(voice, call)
            if (call.skill == cloud.id) {
                val review = assertIs<NeedConfirmation>(decision)
                assertEquals(call, review.preview.call)
                assertIs<Allow>(gate.confirm(review))
            } else assertIs<Allow>(decision)
        }
        val active = permits.last()
        val executor = last.executor
        if (event == Event.CANCEL) assertTrue(executor.cancel(voice))
        val running = worker.submit<SkillResult> { executor.execute(active) }
        try {
            if (event != Event.CANCEL) assertTrue(entered.await(5, TimeUnit.SECONDS))
            when (event) {
                Event.CANCEL_DURING_PREP -> assertTrue(executor.cancel(voice))
                Event.LOCK -> state = ready.copy(locked = true)
                Event.EXPIRE -> state = ready.copy(listeningSessionId = null)
                Event.STALE_DURING_PREP -> assertIs<Outcome.Failed>(first.executor.execute(permits.first()).outcome)
                else -> Unit
            }
        } finally {
            release.countDown()
        }
        val retry = if (event == Event.RETRY) executor.execute(active) else null
        val result = running.get(5, TimeUnit.SECONDS)
        val expected = when (event) {
            Event.CANCEL, Event.CANCEL_DURING_PREP -> Outcome.Cancelled
            Event.LOCK, Event.EXPIRE -> Outcome.Failed("Lệnh đã hết hiệu lực")
            else -> receipt(calls.last())
        }
        assertEquals(SkillResult(voice.turnId, voice.taskId, voice.revision, expected), result)
        if (retry != null) assertEquals(result, retry)
        assertEquals(result, executor.execute(active))
        for (old in permits.dropLast(1)) {
            assertEquals(Outcome.Failed("Lệnh đã hết hiệu lực"), first.executor.execute(old).outcome)
        }
        assertEquals(if (expected is Outcome.Succeeded) 1 else 0, writes.get())
    }
}
