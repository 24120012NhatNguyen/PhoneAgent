package vn.rongmay.core.path

import java.lang.management.ManagementFactory
import com.sun.management.ThreadMXBean
import kotlin.test.*

class PerformanceTest {
    private val spec = screen(480.0, 920.0, RectDp(192.0, 0.0, 288.0, 54.0))
    private val loop = buildLoop(spec)
    private val demo = loop.demo(0)
    private val out = MutableRouteSample()
    private val bounds = FrameBounds()
    private val bean = ManagementFactory.getThreadMXBean() as ThreadMXBean
    private val id = Thread.currentThread().id

    // Same compiled loop for warmup and measurement, including all action phases.
    private fun query(count: Int, timed: Boolean): Double {
        var sum = 0.0
        repeat(count) {
            check(if (timed) demo.sample(it * 16_000_000L % demo.durationNanos, out)
                else loop.sampleAt(it * 3.14159, out))
            loop.bounds(out, bounds)
            sum += bounds.touch.left + out.x + out.y + out.velocityDpPerSecond + out.heightDp
        }
        return sum
    }

    @Test fun zeroAllocationsAndFrameBudget() {
        check(bean.isThreadAllocatedMemorySupported)
        bean.isThreadAllocatedMemoryEnabled = true
        val count = 500_000
        for (timed in listOf(false, true)) {
            repeat(8) {
                bean.getThreadAllocatedBytes(id)
                check(query(50_000, timed).isFinite())
            }
            val start = System.nanoTime()
            val before = bean.getThreadAllocatedBytes(id)
            val sum = query(count, timed)
            val bytes = bean.getThreadAllocatedBytes(id) - before
            val nanos = (System.nanoTime() - start) / count.toDouble()
            println("timed=$timed queries=$count bytes=$bytes ns/query=$nanos sum=$sum")
            assertEquals(0L, bytes)
            assertTrue(nanos < 5000.0)
        }
    }

    @Test fun buildIncludingValidation() {
        repeat(500) { buildLoop(spec) }
        val start = System.nanoTime()
        var sum = 0.0
        repeat(3000) { sum += buildLoop(spec).totalLengthDp }
        val nanos = (System.nanoTime() - start) / 3000.0
        println("ns/build=$nanos sum=$sum")
        assertTrue(nanos < 2_000_000.0)
    }
}
