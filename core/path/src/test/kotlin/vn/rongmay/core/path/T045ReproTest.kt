package vn.rongmay.core.path

import kotlin.math.*
import kotlin.test.*

class T045ReproTest {
    private val loop = buildLoop(screen(400.0, 900.0))
    private val keyboardUp = buildLoop(screen(400.0, 900.0).copy(keyboard = KeyboardDp(700.0)))
    private fun at(m: Motion, ms: Long) = MutableRouteSample().also { m.sample(ms * 1_000_000, it) }

    @Test fun c1() {
        val m = loop.release(200.0, 450.0, 0.0, 900.0, 50.0, false, 0)
        val a = at(m, 50)
        val b = at(m.redirect(50_000_000, 0.0, -900.0, 50.0), 50)
        assertTrue(hypot(a.x - b.x, a.y - b.y) <= 1.1, "nhảy ${a.x},${a.y} -> ${b.x},${b.y}")
    }

    @Test fun c2Dock() {
        val m = loop.release(200.0, 450.0, 0.0, 900.0, 50.0, false, 0)
        assertTrue(at(m, 600).velocityDpPerSecond != 0.0)
        val next = m.resize(50_000_000, keyboardUp).motion
        assertTrue(at(next, 600).velocityDpPerSecond != 0.0, "cú hất mất, dài ${next.durationNanos} ns")
    }

    @Test fun c2Reverse() {
        val m = loop.fling(0, loop.distanceAt(EdgeLocation(1, .2)), 900.0)
        val back = m.redirect(200_000_000, 0.0, -900.0, 50.0)
        assertTrue(at(back, 600).velocityDpPerSecond < 0)
        val next = back.resize(201_000_000, keyboardUp).motion
        val v = at(next, 600).velocityDpPerSecond
        assertTrue(v < 0, "vẫn chạy chiều cũ, v=$v")
    }

    @Test fun c3() {
        val m = loop.fling(0, 987.0, 900.0)
        val t = m.durationNanos - 1_000_000
        val a = MutableRouteSample().also { m.sample(t, it) }
        val n = m.redirect(t, a.tangentX * 900, a.tangentY * 900, 50.0)
        val b = MutableRouteSample().also { n.sample(t + 1_000_000_000, it) }
        assertTrue(hypot(a.x - b.x, a.y - b.y) > 20, "sau 1 giây đi ${hypot(a.x - b.x, a.y - b.y)} dp, v=${b.velocityDpPerSecond}")
    }
}
