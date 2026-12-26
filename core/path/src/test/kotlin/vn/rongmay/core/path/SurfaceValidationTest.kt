package vn.rongmay.core.path

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertIs
import kotlin.test.assertFailsWith

/** Validation happens before the route is built. */
public class SurfaceValidationTest {
    private fun valid(): SurfaceSpec = SurfaceSpec(
        width = 400.0,
        height = 800.0,
        corners = CornerRadiiDp(24.0, 24.0, 24.0, 24.0),
        petRadius = 12.0,
        padding = 4.0,
    )

    @Test public fun emptyWidthIsRejected(): Unit = assertError(valid().copy(width = 0.0), SurfaceError.NON_POSITIVE_SIZE)
    @Test public fun emptyHeightIsRejected(): Unit = assertError(valid().copy(height = 0.0), SurfaceError.NON_POSITIVE_SIZE)
    @Test public fun negativeWidthIsRejected(): Unit = assertError(valid().copy(width = -1.0), SurfaceError.NON_POSITIVE_SIZE)
    @Test public fun nanWidthIsRejected(): Unit = assertError(valid().copy(width = Double.NaN), SurfaceError.NON_FINITE_VALUE)
    @Test public fun infiniteHeightIsRejected(): Unit = assertError(valid().copy(height = Double.POSITIVE_INFINITY), SurfaceError.NON_FINITE_VALUE)
    @Test public fun negativePetRadiusIsRejected(): Unit = assertError(valid().copy(petRadius = -0.1), SurfaceError.NEGATIVE_RADIUS)
    @Test public fun negativeCornerIsRejected(): Unit = assertError(valid().copy(corners = CornerRadiiDp(-1.0, 0.0, 0.0, 0.0)), SurfaceError.NEGATIVE_RADIUS)
    @Test public fun negativeInsetIsRejected(): Unit = assertError(valid().copy(systemInsets = InsetsDp(-1.0, 0.0, 0.0, 0.0)), SurfaceError.NEGATIVE_RADIUS)
    @Test public fun cutoutOutsideLeftIsRejected(): Unit = assertError(valid().copy(cutouts = listOf(CutoutDp(RectDp(-1.0, 0.0, 10.0, 10.0)))), SurfaceError.CUTOUT_OUTSIDE_SURFACE)
    @Test public fun invertedCutoutIsRejected(): Unit = assertError(valid().copy(cutouts = listOf(CutoutDp(RectDp(20.0, 20.0, 10.0, 30.0)))), SurfaceError.CUTOUT_OUTSIDE_SURFACE)
    @Test public fun keyboardBelowZeroIsRejected(): Unit = assertError(valid().copy(keyboard = KeyboardDp(-1.0)), SurfaceError.KEYBOARD_OUTSIDE_SURFACE)
    @Test public fun keyboardBeyondHeightIsRejected(): Unit = assertError(valid().copy(keyboard = KeyboardDp(801.0)), SurfaceError.KEYBOARD_OUTSIDE_SURFACE)
    @Test public fun keyboardNaNIsRejected(): Unit = assertError(valid().copy(keyboard = KeyboardDp(Double.NaN)), SurfaceError.KEYBOARD_OUTSIDE_SURFACE)
    @Test public fun veryLongCutoutListRemainsTyped(): Unit {
        val many = List(10_000) { CutoutDp(RectDp(0.0, 0.0, 1.0, 1.0)) }
        assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(valid().copy(cutouts = many)))
    }
    @Test public fun hugeFiniteDimensionsAreRejectedBeforeDerivedOverflow(): Unit {
        val result = SurfaceValidator.validate(valid().copy(width = Double.MAX_VALUE, height = Double.MAX_VALUE))
        assertEquals(SurfaceError.NON_FINITE_VALUE, assertIs<SurfaceBuild.Rejected>(result).error)
    }
    @Test public fun tinyPositiveDimensionsRemainAValue(): Unit {
        assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(valid().copy(width = Double.MIN_VALUE, height = Double.MIN_VALUE)))
    }
    @Test public fun contradictoryKeyboardAndCutoutStillReturnsAValue(): Unit {
        val input = valid().copy(
            keyboard = KeyboardDp(200.0),
            cutouts = listOf(CutoutDp(RectDp(0.0, 0.0, 400.0, 300.0))),
        )
        assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(input))
    }
    private fun assertError(spec: SurfaceSpec, expected: SurfaceError): Unit {
        val rejected = assertIs<SurfaceBuild.Rejected>(SurfaceValidator.validate(spec))
        assertEquals(expected, rejected.error)
    }

    private fun base(
        width: Double = 360.0,
        height: Double = 720.0,
        cutouts: List<CutoutDp> = emptyList(),
        systemInsets: InsetsDp = InsetsDp(0.0, 0.0, 0.0, 0.0),
        gestureInsets: InsetsDp = InsetsDp(0.0, 0.0, 0.0, 0.0),
        petRadius: Double = 12.0,
        padding: Double = 4.0,
    ): SurfaceSpec = SurfaceSpec(
        width = width,
        height = height,
        corners = CornerRadiiDp(8.0, 8.0, 8.0, 8.0),
        cutouts = cutouts,
        systemInsets = systemInsets,
        gestureInsets = gestureInsets,
        keyboard = KeyboardDp(height - 80.0),
        petRadius = petRadius,
        padding = padding,
    )

    @Test public fun overflowingMarginIsRejectedBeforeGeometry(): Unit {
        val huge = Double.MAX_VALUE * 0.75
        val result = SurfaceValidator.validate(base(petRadius = huge, padding = huge))
        assertEquals(SurfaceError.NON_FINITE_VALUE, assertIs<SurfaceBuild.Rejected>(result).error)
    }

    @Test public fun overflowingInsetSumIsRejectedBeforeGeometry(): Unit {
        val huge = Double.MAX_VALUE * 0.75
        val result = SurfaceValidator.validate(
            base(systemInsets = InsetsDp(huge, 0.0, 0.0, 0.0), gestureInsets = InsetsDp(huge, 0.0, 0.0, 0.0)),
        )
        assertEquals(SurfaceError.NON_FINITE_VALUE, assertIs<SurfaceBuild.Rejected>(result).error)
    }

    @Test public fun validatedSurfaceSnapshotsAdapterCutoutList(): Unit {
        val mutableCutouts = mutableListOf(CutoutDp(RectDp(120.0, 0.0, 240.0, 40.0)))
        val validated = assertIs<SurfaceBuild.Ready>(SurfaceValidator.validate(base(cutouts = mutableCutouts))).surface
        mutableCutouts += CutoutDp(RectDp(0.0, 200.0, 40.0, 400.0))
        assertEquals(1, validated.spec.cutouts.size)
        assertFailsWith<UnsupportedOperationException> {
            (validated.spec.cutouts as MutableList<CutoutDp>).clear()
        }
    }
}
