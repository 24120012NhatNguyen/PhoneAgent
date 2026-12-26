package vn.rongmay.core.skill

import kotlin.random.Random
import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class SequenceTest {
    @Test fun twentyThousandEventSequences() {
        val seed = 220126
        val random = Random(seed)
        val cloud = definition(Risk.CLOUD, schema = mapOf("value" to Parameter.Integer(0, 2)))
        var total = 0
        repeat(20_000) { index ->
            val trace = mutableListOf<Int>()
            fun context() = "Hạt giống $seed, chuỗi $index, sự kiện $trace"
            var state = ready
            var pending: NeedConfirmation? = null
            var valid: Allow? = null
            var executing: Allow? = null
            var expected: IntentProposal.Call? = null
            var effects = 0
            var closed = false
            val reviews = mutableListOf<NeedConfirmation>()
            val permits = mutableListOf<Allow>()
            val registry = SkillRegistry()
            fun safe() = !state.locked && "write" in state.permissions && state.revision == 1L
            registry.register(cloud) {
                assertTrue(safe() && !closed && executing != null && executing === valid, context())
                assertEquals(expected, it.request.call, context())
                assertEquals(turn, it.request.turn, context())
                assertEquals(1, ++effects, context())
                total++
                success
            }
            val gate = PolicyGate(registry) { _, _ -> state }
            repeat(18) {
                val event = random.nextInt(12)
                trace += event
                when (event) {
                    0, 1, 2 -> {
                        val call = IntentProposal.Call(cloud, mapOf("value" to Argument.Integer(event)))
                        val decision = gate.decide(turn, call)
                        if (closed || !safe()) {
                            assertFalse(decision is NeedConfirmation || decision is Allow, context())
                            pending = null
                        } else {
                            expected = call
                            pending = assertIs<NeedConfirmation>(decision, context())
                            reviews += decision
                        }
                        valid = null
                    }
                    3, 4 -> if (reviews.isNotEmpty()) {
                        val review = if (event == 3) reviews.last() else reviews.random(random)
                        val decision = gate.confirm(review)
                        if (review === pending && safe() && !closed) {
                            valid = assertIs<Allow>(decision, context())
                            permits += decision
                        } else assertFalse(decision is Allow, context())
                        if (review === pending) pending = null
                    }
                    5, 6, 7 -> if (permits.isNotEmpty()) {
                        val permit = if (event == 5) permits.random(random) else permits.last()
                        executing = permit
                        val shouldRun = permit === valid && safe() && !closed
                        val before = effects
                        gate.executor.execute(permit)
                        assertEquals(before + if (shouldRun) 1 else 0, effects, context())
                        if (permit === valid) valid = null
                        if (shouldRun) closed = true
                        executing = null
                    }
                    8 -> state = state.copy(locked = !state.locked)
                    9 -> state = state.copy(permissions = if ("write" in state.permissions) setOf("read") else ready.permissions)
                    10 -> state = state.copy(revision = 2)
                    11 -> if (pending != null || valid != null) {
                        assertTrue(gate.executor.cancel(turn), context())
                        closed = true
                        pending = null
                        valid = null
                    }
                }
            }
        }
        assertTrue(total > 500, "Hạt giống $seed chỉ có $total chuỗi chạy được")
    }
}
