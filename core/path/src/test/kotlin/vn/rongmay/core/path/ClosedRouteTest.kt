package vn.rongmay.core.path

import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertIs
import kotlin.test.assertTrue

public class ClosedRouteTest {
    private fun surface(width: Double = 1080.0, height: Double = 2200.0): ValidatedSurface {
        val raw = SurfaceSpec(
            width = width,
            height = height,
            corners = CornerRadiiDp(64.0, 32.0, 48.0, 24.0),
            systemInsets = InsetsDp(0.0, 80.0, 0.0, 70.0),
            gestureInsets = InsetsDp(12.0, 0.0, 12.0, 0.0),
            keyboard = KeyboardDp(height),
            petRadius = 22.0,
            padding = 6.0,
        )
        return (SurfaceValidator.validate(raw) as SurfaceBuild.Ready).surface
    }

    @Test public fun `route handles ten ordinary surfaces`() {
        val output = MutableRouteSample()
        for (i in 0 until 10) {
            val built = RouteBuilder.build(surface(320.0 + i * 80.0, 640.0 + i * 140.0))
            val ready = assertIs<RouteBuildContract.Ready>(built)
            assertTrue(ready.route.totalLengthDp > 0.0)
            for (j in 0 until 32) {
                assertTrue(ready.route.sampleAt(ready.route.totalLengthDp * j / 32.0, output))
                assertTrue(output.x.isFinite() && output.y.isFinite())
                assertTrue(output.edge in 0..3)
                assertTrue(output.edgeFraction in 0.0..1.0)
            }
        }
    }

    @Test public fun `location round trip preserves a point`() {
        val route = assertIs<RouteBuildContract.Ready>(RouteBuilder.build(surface())).route
        val a = MutableRouteSample()
        val b = MutableRouteSample()
        route.sampleAt(route.totalLengthDp * .37, a)
        val location = EdgeLocation(a.edge, a.edgeFraction)
        route.sampleAt(route.distanceAt(location), b)
        assertEquals(a.x, b.x, 1e-6)
        assertEquals(a.y, b.y, 1e-6)
    }

    @Test public fun `unknown keyboard hides instead of guessing`() {
        val result = RouteBuilder.build(assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(surface().spec.copy(keyboard = KeyboardDp(null)))).surface)
        assertEquals(HiddenReason.KEYBOARD_UNKNOWN, assertIs<RouteBuildContract.Hidden>(result).reason)
    }

    @Test public fun `top cutout keeps the loop`() {
        val withNotch = surface().spec.copy(cutouts = listOf(CutoutDp(RectDp(430.0, 0.0, 650.0, 140.0))))
        val result = RouteBuilder.build(assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(withNotch)).surface)
        with(assertIs<RouteBuildContract.Ready>(result)) {
            val out = MutableRouteSample()
            for (i in 0 until 200) {
                result.route.sampleAt(result.route.totalLengthDp * i / 200.0, out)
                assertTrue(!(out.x in 402.0..678.0 && out.y in -28.0..168.0))
            }
        }
    }

    @Test fun foldCanUseSmallerPaneWhenLargerPaneIsObstructed() {
        val hinge = RectDp(230.0, 0.0, 243.0, 700.0)
        val blocked = RectDp(244.0, 0.0, 640.0, 700.0)
        val loop = buildLoop(screen(640.0, 700.0, hinge, blocked))
        assertTrue(loop.parts.all { it.x < hinge.left - 24 })
    }

    @Test public fun `zero and huge corners never produce nonfinite output`() {
        val output = MutableRouteSample()
        val zero = surface().spec.copy(corners = CornerRadiiDp(0.0, 0.0, 0.0, 0.0))
        val huge = surface().spec.copy(corners = CornerRadiiDp(20_000.0, 20_000.0, 20_000.0, 20_000.0))
        for (raw in listOf(zero, huge)) {
            val result = RouteBuilder.build(assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(raw)).surface)
            if (result is RouteBuildContract.Ready) {
                result.route.sampleAt(0.0, output)
                assertTrue(output.x.isFinite() && output.y.isFinite())
            }
        }
    }

    @Test public fun `invalid distance fails without poisoning buffer`() {
        val route = assertIs<RouteBuildContract.Ready>(RouteBuilder.build(surface())).route
        val output = MutableRouteSample()
        output.x = 17.0
        assertTrue(!route.sampleAt(Double.NaN, output))
        assertEquals(ActionPhase.HIDDEN, output.phase)
        assertEquals(17.0, output.x)
        assertTrue(abs(route.totalLengthDp) > 1.0)
    }

    @Test public fun `narrow obstacle between samples still leaves room`() {
        val raw = SurfaceSpec(
            width = 600.0,
            height = 600.0,
            corners = CornerRadiiDp(250.0, 250.0, 250.0, 250.0),
            keyboard = KeyboardDp(600.0),
            cutouts = listOf(CutoutDp(RectDp(56.70, 93.25, 56.80, 93.35))),
        )
        val checked = assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(raw)).surface
        val loop = assertIs<RouteBuildContract.Ready>(RouteBuilder.build(checked)).route
        assertTrue(loop.parts.none { it.overlaps(raw.cutouts.single().bounds) })
    }

    @Test public fun `location rejects nonfinite distance`() {
        val route = assertIs<RouteBuildContract.Ready>(RouteBuilder.build(surface())).route
        assertFailsWith<IllegalArgumentException> { route.locationAt(Double.NaN) }
        assertFailsWith<IllegalArgumentException> { route.locationAt(Double.POSITIVE_INFINITY) }
    }

    @Test public fun `location lookup does not use a sample buffer`() {
        val route = assertIs<RouteBuildContract.Ready>(RouteBuilder.build(surface())).route
        repeat(256) { index ->
            val location = route.locationAt(index.toDouble() * route.totalLengthDp / 256.0)
            assertTrue(location.edge in 0..3 && location.fraction in 0.0..1.0)
        }
    }
}
