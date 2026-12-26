package vn.rongmay.core.path

import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class HotPathTest {
    private val route = buildLoop(screen())
    private val hot = HotPath(route)

    @Test fun hugeAndNegativeDistancesWrapWithFiniteUnitDirections() {
        val a = MutableRouteSample()
        val b = MutableRouteSample()
        for (distance in listOf(-1e300, -1e12, -17.0, 0.0, 1e12, 1e300)) {
            assertTrue(hot.sampleAt(distance, a))
            assertTrue(hot.sampleAt(route.distanceAt(route.locationAt(distance)), b))
            assertTrue(abs(a.x - b.x) < 1e-6 && abs(a.y - b.y) < 1e-6)
            assertTrue(abs(a.tangentX * a.inwardX + a.tangentY * a.inwardY) < 1e-8)
            assertTrue(abs(a.inwardX * a.inwardX + a.inwardY * a.inwardY - 1.0) < 1e-8)
        }
        route.sampleAt(-17.0, a)
        route.sampleAt(route.totalLengthDp - 17, b)
        assertTrue(a.x == b.x && a.y == b.y)
    }

    @Test fun invalidInputClearsStaleAnimationState() {
        val p = MutableRouteSample()
        route.demo(0).sample(90_000_000, p)
        assertFalse(route.sampleAt(Double.NaN, p))
        assertTrue(p.phase == ActionPhase.HIDDEN && p.velocityDpPerSecond == 0.0 && p.heightDp == 0.0)
    }

    @Test fun concurrentQueriesUseIndependentOutputs() {
        val demo = route.demo(0)
        val workers = java.util.concurrent.Executors.newFixedThreadPool(2)
        try {
            val query = java.util.concurrent.Callable {
                val p = MutableRouteSample()
                var sum = 0.0
                repeat(5000) { check(demo.sample(it * 1_000_000L, p)); sum += p.x + p.vy }
                sum
            }
            val a = workers.submit(query)
            val b = workers.submit(query)
            assertTrue(a.get() == b.get())
        } finally {
            workers.shutdownNow()
        }
    }

    private open class InvalidOutputRoute(private val mode: Int) : RoutePlanContract {
        override val totalLengthDp: Double = 400.0
        override fun sampleAt(distanceDp: Double, out: MutableRouteSample): Boolean {
            out.x = if (mode == 0) Double.NaN else 10.0
            out.y = 10.0
            out.tangentX = 1.0; out.tangentY = 0.0
            out.inwardX = 0.0; out.inwardY = 1.0
            out.edge = if (mode == 1) 4 else 0
            out.edgeFraction = when (mode) { 2 -> 1.2; 5 -> -0.1; else -> 0.5 }
            out.velocityDpPerSecond = if (mode == 3) Double.POSITIVE_INFINITY else 900.0
            out.phase = ActionPhase.RUN
            out.phaseProgress = when (mode) { 4 -> -0.1; 6 -> 1.1; else -> 0.5 }
            return true
        }
        override fun locationAt(distanceDp: Double): EdgeLocation = EdgeLocation(0, 0.0)
        override fun distanceAt(location: EdgeLocation): Double = 0.0
    }

    private class NonFiniteLengthRoute : InvalidOutputRoute(0) {
        override val totalLengthDp: Double = Double.NaN
    }

    private class FailingRoute : RoutePlanContract {
        override val totalLengthDp: Double = 400.0
        override fun sampleAt(distanceDp: Double, out: MutableRouteSample): Boolean = false
        override fun locationAt(distanceDp: Double): EdgeLocation = EdgeLocation(0, 0.0)
        override fun distanceAt(location: EdgeLocation): Double = 0.0
    }

    private class ZeroLengthRoute : InvalidOutputRoute(0) {
        override val totalLengthDp: Double = 0.0
    }

    private class NegativeLengthRoute : InvalidOutputRoute(0) {
        override val totalLengthDp: Double = -1.0
    }

    private class CountingRoute : RoutePlanContract {
        override val totalLengthDp: Double = 400.0
        var calls: Int = 0
        override fun sampleAt(distanceDp: Double, out: MutableRouteSample): Boolean { calls++; return true }
        override fun locationAt(distanceDp: Double): EdgeLocation = EdgeLocation(0, 0.0)
        override fun distanceAt(location: EdgeLocation): Double = 0.0
    }

    @Test public fun rejectsEveryInvalidOutputField(): Unit {
        for (mode in 0..6) assertFalse(HotPath(InvalidOutputRoute(mode)).sampleAt(10.0, MutableRouteSample()))
    }

    @Test public fun rejectsNonFiniteRouteLengthBeforeDelegation(): Unit {
        assertFalse(HotPath(NonFiniteLengthRoute()).sampleAt(10.0, MutableRouteSample()))
    }

    @Test public fun propagatesRouteFailureWithoutFabricatingSuccess(): Unit {
        assertFalse(HotPath(FailingRoute()).sampleAt(10.0, MutableRouteSample()))
    }

    @Test public fun rejectsZeroAndNegativeRouteLength(): Unit {
        assertFalse(HotPath(ZeroLengthRoute()).sampleAt(10.0, MutableRouteSample()))
        assertFalse(HotPath(NegativeLengthRoute()).sampleAt(10.0, MutableRouteSample()))
    }

    @Test public fun doesNotDelegateNonFiniteDistance(): Unit {
        val route = CountingRoute()
        assertFalse(HotPath(route).sampleAt(Double.NaN, MutableRouteSample()))
        assertTrue(route.calls == 0)
    }

}
