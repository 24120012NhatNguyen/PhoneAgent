package vn.rongmay.app

import java.util.Random
import kotlin.math.abs
import kotlin.test.*

class PetMindTest {
    private fun run(mind: PetMind, from: Long, to: Long, each: (Long) -> Unit = {}) {
        var t = from
        while (t <= to) {
            mind.tick(t)
            each(t)
            t += 16
        }
    }

    @Test fun itBlinksOnItsOwnAndBreathes() {
        val mind = PetMind(Random(1))
        var closed = false
        var low = 0f
        var high = 0f
        run(mind, 1, 12_000) {
            if (mind.posture.lid > .9f) closed = true
            low = minOf(low, mind.posture.breath)
            high = maxOf(high, mind.posture.breath)
        }
        assertTrue(closed)
        assertTrue(low < -.9f && high > .9f)
    }

    @Test fun eachTouchAnswersDifferentlyAndThenSettles() {
        val seen = Touch.entries.map { touch ->
            val mind = PetMind(Random(2))
            run(mind, 1, 500)
            mind.react(touch, 500)
            run(mind, 516, 1000)
            val p = mind.posture
            val shot = listOf(p.lid, p.headTilt, p.headY, p.earL, p.tail, p.wingL, p.lean, p.dilate, p.happy.toString())
            run(mind, 1016, 6000)
            assertNull(mind.reaction)
            shot
        }
        assertEquals(seen.size, seen.toSet().size)
    }

    @Test fun headPatClosesEyesHappily() {
        val mind = PetMind(Random(3))
        run(mind, 1, 300)
        mind.react(Touch.HEAD, 300)
        run(mind, 316, 900)
        assertTrue(mind.posture.happy)
        assertTrue(mind.posture.lid > .95f)
    }

    @Test fun eyesFollowTheFinger() {
        val mind = PetMind(Random(4))
        run(mind, 1, 300)
        mind.look(1f, -1f)
        run(mind, 316, 900)
        assertTrue(mind.posture.gazeX > .8f && mind.posture.gazeY < -.8f)
    }

    @Test fun reducedMotionStaysStill() {
        val mind = PetMind(Random(5))
        mind.still = true
        assertNull(mind.tick(1))
        assertNull(mind.tick(5000))
        val p = mind.posture
        assertTrue(abs(p.breath) + abs(p.tail) + abs(p.headTilt) + abs(p.wingL) == 0f)
        mind.react(Touch.HEAD, 5000)
        assertNotNull(mind.tick(5016))
        assertTrue(p.lid > .95f)
    }

    @Test fun calmBreathingRunsAtLowRate() {
        val mind = PetMind(Random(6))
        var slow = 0
        var total = 0
        var t = 1L
        while (t < 30_000) {
            val wait = mind.tick(t)!!
            total += wait.toInt()
            if (wait >= 48) slow += wait.toInt()
            t += wait
        }
        // Phần lớn thời gian đứng yên thì không vẽ dày.
        assertTrue(slow > total / 3, "slow=$slow total=$total")
    }
}
