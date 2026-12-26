package vn.rongmay.core.contract

public enum class Surface { EDGE, NEST, WALLPAPER, PANEL }
public enum class Mode { COMPACT, PLAY, REST }

public data class SafeArea(
    public val left: Int,
    public val top: Int,
    public val right: Int,
    public val bottom: Int
) {
    init { require(left >= 0 && top >= 0 && right > left && bottom > top) }
}

public data class SurfaceState(
    public val surface: Surface,
    public val locked: Boolean,
    public val visible: Boolean,
    public val safeArea: SafeArea,
    public val reduceMotion: Boolean,
    public val mode: Mode
) : VersionedContract
