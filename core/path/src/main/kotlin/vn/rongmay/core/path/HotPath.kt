package vn.rongmay.core.path

/**
 * Allocation-free frame adapter around a cold-built route.
 * Geometry ownership stays with the RoutePlanContract; this class only validates the hot result.
 */
public class HotPath(private val route: RoutePlanContract) {
    /** Writes into [out] and returns false for invalid input or an invalid route sample. */
    public fun sampleAt(distanceDp: Double, out: MutableRouteSample): Boolean {
        val length = route.totalLengthDp
        if (!distanceDp.isFinite() || !length.isFinite() || length <= 0.0) return false
        if (!route.sampleAt(distanceDp, out)) return false
        return out.x.isFinite() && out.y.isFinite() &&
            out.tangentX.isFinite() && out.tangentY.isFinite() &&
            out.inwardX.isFinite() && out.inwardY.isFinite() &&
            out.edge in 0..3 && out.edgeFraction in 0.0..1.0 &&
            out.velocityDpPerSecond.isFinite() &&
            out.phaseProgress.isFinite() && out.phaseProgress in 0.0..1.0
    }
}
