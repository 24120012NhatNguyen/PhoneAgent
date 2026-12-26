package vn.rongmay.core.path

import java.util.Collections

/** Rectangle in dp; right and bottom are exclusive. */
public data class RectDp(
    public val left: Double,
    public val top: Double,
    public val right: Double,
    public val bottom: Double,
)

/** Four independent rounded-corner radii, clockwise from top-left. */
public data class CornerRadiiDp(
    public val topLeft: Double,
    public val topRight: Double,
    public val bottomRight: Double,
    public val bottomLeft: Double,
)

/** System and gesture insets supplied by the adapter layer. */
public data class InsetsDp(
    public val left: Double,
    public val top: Double,
    public val right: Double,
    public val bottom: Double,
)

/** A display cutout expressed without an Android dependency. */
public data class CutoutDp(public val bounds: RectDp)

/** Null keyboard top means the adapter has no reliable IME boundary. */
public data class KeyboardDp(public val top: Double?, public val bounds: RectDp? = null)

/** Untrusted adapter input. It must pass [SurfaceValidator] before geometry sees it. */
public data class SurfaceSpec(
    public val width: Double,
    public val height: Double,
    public val corners: CornerRadiiDp,
    public val cutouts: List<CutoutDp> = emptyList(),
    public val systemInsets: InsetsDp = InsetsDp(0.0, 0.0, 0.0, 0.0),
    public val gestureInsets: InsetsDp = InsetsDp(0.0, 0.0, 0.0, 0.0),
    public val keyboard: KeyboardDp = KeyboardDp(null),
    public val petRadius: Double = 0.0,
    public val padding: Double = 0.0,
)

public enum class SurfaceError {
    NON_FINITE_VALUE,
    NON_POSITIVE_SIZE,
    NEGATIVE_RADIUS,
    INVALID_RECTANGLE,
    CUTOUT_OUTSIDE_SURFACE,
    UNREALISTIC_SIZE,
    KEYBOARD_OUTSIDE_SURFACE,
}

public sealed interface SurfaceBuild {
    public data class Ready(public val surface: ValidatedSurface) : SurfaceBuild
    public data class Rejected(public val error: SurfaceError) : SurfaceBuild
}

/** Validated immutable input; the constructor is not callable by the Android adapter. */
public class ValidatedSurface internal constructor(spec: SurfaceSpec) {
    /** Defensive snapshot; adapter-owned mutable cutout lists cannot change a validated surface. */
    public val spec: SurfaceSpec = spec.copy(
        cutouts = Collections.unmodifiableList(spec.cutouts.toList()),
    )
}

public object SurfaceValidator {
    public fun validate(spec: SurfaceSpec): SurfaceBuild {
        val numbers = listOf(
            spec.width, spec.height, spec.petRadius, spec.padding,
            spec.corners.topLeft, spec.corners.topRight, spec.corners.bottomRight, spec.corners.bottomLeft,
            spec.systemInsets.left, spec.systemInsets.top, spec.systemInsets.right, spec.systemInsets.bottom,
            spec.gestureInsets.left, spec.gestureInsets.top, spec.gestureInsets.right, spec.gestureInsets.bottom,
        )
        if (numbers.any { !it.isFinite() }) return SurfaceBuild.Rejected(SurfaceError.NON_FINITE_VALUE)
        if (spec.width <= 0.0 || spec.height <= 0.0) return SurfaceBuild.Rejected(SurfaceError.NON_POSITIVE_SIZE)
        if (numbers.any { it < 0.0 }) return SurfaceBuild.Rejected(SurfaceError.NEGATIVE_RADIUS)
        if (!validRectangles(spec.cutouts, spec.width, spec.height)) return SurfaceBuild.Rejected(SurfaceError.CUTOUT_OUTSIDE_SURFACE)
        val keyboardTop = spec.keyboard.top
        if (keyboardTop != null && (!keyboardTop.isFinite() || keyboardTop < 0.0 || keyboardTop > spec.height)) {
            return SurfaceBuild.Rejected(SurfaceError.KEYBOARD_OUTSIDE_SURFACE)
        }
        if (!finiteDerivedGeometry(spec)) return SurfaceBuild.Rejected(SurfaceError.NON_FINITE_VALUE)
        // Preserve sub-dp precision in distance and time calculations.
        if (numbers.any { it > 1e7 }) return SurfaceBuild.Rejected(SurfaceError.UNREALISTIC_SIZE)
        spec.keyboard.bounds?.let {
            if (it.top != keyboardTop || !validRectangles(listOf(CutoutDp(it)), spec.width, spec.height)) {
                return SurfaceBuild.Rejected(SurfaceError.INVALID_RECTANGLE)
            }
        }
        return SurfaceBuild.Ready(ValidatedSurface(spec))
    }

    /** Reject finite inputs whose sums/differences would become infinity in a route build. */
    private fun finiteDerivedGeometry(spec: SurfaceSpec): Boolean {
        val margin = spec.petRadius + spec.padding
        val left = spec.systemInsets.left + spec.gestureInsets.left + margin
        val top = spec.systemInsets.top + spec.gestureInsets.top + margin
        val right = spec.width - spec.systemInsets.right - spec.gestureInsets.right - margin
        val bottom = spec.height - spec.systemInsets.bottom - spec.gestureInsets.bottom - margin
        val keyboard = spec.keyboard.top?.let { it - margin } ?: 0.0
        if (!margin.isFinite() || !left.isFinite() || !top.isFinite() || !right.isFinite() ||
            !bottom.isFinite() || !keyboard.isFinite() ||
            !(spec.width * 2.0 + spec.height * 2.0).isFinite()
        ) return false
        return spec.cutouts.all { cutout ->
            val r = cutout.bounds
            (r.left - margin).isFinite() && (r.top - margin).isFinite() &&
                (r.right + margin).isFinite() && (r.bottom + margin).isFinite()
        }
    }

    private fun validRectangles(cutouts: List<CutoutDp>, width: Double, height: Double): Boolean = cutouts.all {
        val r = it.bounds
        listOf(r.left, r.top, r.right, r.bottom).all { value -> value.isFinite() } &&
            r.left >= 0.0 && r.top >= 0.0 && r.right <= width && r.bottom <= height &&
            r.right > r.left && r.bottom > r.top
    }
}

public data class EdgeLocation(public val edge: Int, public val fraction: Double) {
    init {
        require(edge in 0..3) { "Cạnh đường chạy phải là một trong bốn cạnh." }
        require(fraction.isFinite() && fraction in 0.0..1.0) { "Vị trí trên cạnh phải từ 0 đến 1." }
    }
}

public enum class ActionPhase { RUN, RETRACT, LAUNCH, LAND, FLY, BIND, PARKED, DOCK, FADE, HIDDEN }

/** Caller-owned hot-path output. A route implementation must write into this object. */
public class MutableRouteSample {
    public var x: Double = 0.0
    public var y: Double = 0.0
    public var tangentX: Double = 0.0
    public var tangentY: Double = 0.0
    public var inwardX: Double = 0.0
    public var inwardY: Double = 0.0
    public var edge: Int = 0
    public var edgeFraction: Double = 0.0
    public var velocityDpPerSecond: Double = 0.0
    public var phase: ActionPhase = ActionPhase.PARKED
    public var phaseProgress: Double = 0.0
    public var heightDp: Double = 0.0
    public var shadow: Double = 1.0
    public var wingBeat: Double = 0.0
    public var fadeFromX: Double = 0.0
    public var fadeFromY: Double = 0.0
    public var alpha: Double = 1.0
    public val vx: Double get() = velocityDpPerSecond * tangentX
    public val vy: Double get() = velocityDpPerSecond * tangentY
}

public interface RoutePlanContract {
    public val totalLengthDp: Double
    public fun sampleAt(distanceDp: Double, out: MutableRouteSample): Boolean
    public fun locationAt(distanceDp: Double): EdgeLocation
    public fun distanceAt(location: EdgeLocation): Double
}

public enum class RouteError { INVALID_SURFACE, NON_FINITE_DISTANCE, NO_SAFE_LOOP }
public enum class HiddenReason { TOO_NARROW, OCCLUDED, KEYBOARD_UNKNOWN }

public sealed interface RouteBuildContract {
    public data class Ready(public val route: Loop) : RouteBuildContract
    public data class Hidden(public val reason: HiddenReason) : RouteBuildContract
    public data class Rejected(public val error: RouteError) : RouteBuildContract
}

public data class Projection(
    public val from: EdgeLocation,
    public val to: EdgeLocation,
    public val durationNanos: Long,
    public val fromX: Double, public val fromY: Double,
    public val toX: Double, public val toY: Double,
)

public enum class ClockError { TIMESTAMP_WENT_BACK }
public sealed interface ClockResult {
    public data object Accepted : ClockResult
    public data class Rejected(public val error: ClockError) : ClockResult
}

/** Monotonic timestamp gate; it never silently clamps a rollback. */
public class MotionClock(private var lastNanos: Long = Long.MIN_VALUE) {
    public fun accept(timestampNanos: Long): ClockResult = if (timestampNanos < lastNanos) {
        ClockResult.Rejected(ClockError.TIMESTAMP_WENT_BACK)
    } else {
        lastNanos = timestampNanos
        ClockResult.Accepted
    }
}
