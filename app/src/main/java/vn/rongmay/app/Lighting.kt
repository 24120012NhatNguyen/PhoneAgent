package vn.rongmay.app

import kotlin.math.floor

// Ánh sáng theo giờ thật, màu viền rút từ hình nền của máy.
internal class Light {
    var red = 1f
    var green = 1f
    var blue = 1f
    var rim = 0
    var rimAlpha = 0f
    var lift = 0f      // nâng vùng tối của con đen khi nền cũng tối
    var shadow = 0f
    var halo = 0
    var haloAlpha = 0f
    var glow = 0f      // vân ngọc, mép cánh, mắt phát sáng
    var night = 0f
    var skyTop = 0
    var skyBottom = 0
    var far = 0        // đồi xa
    var near = 0       // đồi gần
    var ink = 0        // chữ trên trời
}

internal object Lighting {
    private class Key(
        val hour: Float, val r: Float, val g: Float, val b: Float, val rim: Int,
        val glow: Float, val night: Float, val top: Int, val bottom: Int, val far: Int, val near: Int, val ink: Int
    )

    private val keys = arrayOf(
        Key(0f, .84f, .87f, 1.00f, 0x9FC4FF, 1f, 1f, 0x0D1B22, 0x27444A, 0x1C3237, 0x101F23, 0xF3EBDD),
        Key(5f, .86f, .88f, 1.00f, 0xB5C8FF, .85f, .85f, 0x1B2B3A, 0x6B6A72, 0x3D4650, 0x252E36, 0xF3EBDD),
        Key(6.5f, 1.02f, .95f, .93f, 0xFFC9A8, .25f, .2f, 0xF2C9B4, 0xFBE8CF, 0xC9A592, 0x8F7468, 0x3B2A24),
        Key(9f, 1.00f, 1.00f, 1.00f, 0xFFF4DC, 0f, 0f, 0xCFE3DC, 0xF8F0DD, 0xA9C2B4, 0x6F8F80, 0x22332E),
        Key(15.5f, 1.01f, .99f, .97f, 0xFFF0CF, 0f, 0f, 0xD6E2D2, 0xFAEBCF, 0xB0BC9F, 0x77876A, 0x2B3125),
        Key(17.5f, 1.05f, .93f, .84f, 0xFFB366, .2f, .15f, 0xC9785A, 0xF6C98B, 0x9C6254, 0x5E3D39, 0x2E1710),
        Key(19f, .92f, .88f, .94f, 0xE59A8A, .7f, .7f, 0x2B3447, 0xA8675B, 0x4A3A44, 0x2A242D, 0xF6E9DA),
        Key(21f, .85f, .88f, 1.00f, 0x9FC4FF, 1f, 1f, 0x0F1E26, 0x2C4A4D, 0x1D3439, 0x112126, 0xF3EBDD),
        Key(24f, .84f, .87f, 1.00f, 0x9FC4FF, 1f, 1f, 0x0D1B22, 0x27444A, 0x1C3237, 0x101F23, 0xF3EBDD)
    )

    fun mix(a: Int, b: Int, t: Float): Int {
        var out = 0
        for (shift in intArrayOf(16, 8, 0)) {
            val x = a shr shift and 255
            val y = b shr shift and 255
            out = out or ((x + (y - x) * t).toInt().coerceIn(0, 255) shl shift)
        }
        return out
    }

    fun luminance(color: Int): Float =
        (.2126f * (color shr 16 and 255) + .7152f * (color shr 8 and 255) + .0722f * (color and 255)) / 255f

    // Kéo màu hình nền lên đủ sáng và đủ no để làm ánh hắt.
    fun tintFrom(color: Int): Int {
        val r = color shr 16 and 255
        val g = color shr 8 and 255
        val b = color and 255
        val top = maxOf(r, g, b)
        if (top == 0) return 0xC8D4E8
        val k = 255f / top
        val bright = (floor(r * k).toInt() shl 16) or (floor(g * k).toInt() shl 8) or floor(b * k).toInt()
        return mix(bright, 0xFFFFFF, .18f)
    }

    // Màu rực nhất trong các màu chủ đạo: nền hoàng hôn cho viền cam, nền đêm cho viền lạnh.
    fun accent(colors: IntArray): Int? {
        var best: Int? = null
        var most = -1
        for (color in colors) {
            val r = color shr 16 and 255
            val g = color shr 8 and 255
            val b = color and 255
            val chroma = maxOf(r, g, b) - minOf(r, g, b) + maxOf(r, g, b) / 6
            if (chroma > most) {
                most = chroma
                best = color
            }
        }
        return best
    }

    // wall: màu chủ đạo của hình nền, accent: màu rực nhất; null khi máy không cho biết.
    fun at(hour: Float, wall: Int?, darkDragon: Boolean, out: Light, accent: Int? = wall) {
        val h = ((hour % 24) + 24) % 24
        var i = 0
        while (i < keys.size - 2 && h >= keys[i + 1].hour) i++
        val a = keys[i]
        val b = keys[i + 1]
        val t = ((h - a.hour) / (b.hour - a.hour)).coerceIn(0f, 1f)
        fun lerp(x: Float, y: Float) = x + (y - x) * t
        out.red = lerp(a.r, b.r)
        out.green = lerp(a.g, b.g)
        out.blue = lerp(a.b, b.b)
        // Con trắng là trắng ngọc trai. Để nguyên ánh chiều ấm thì nó ngả màu da người.
        if (!darkDragon) {
            out.red = (1 + (out.red - 1) * .35f) * .955f
            out.green = 1 + (out.green - 1) * .35f
            out.blue = (1 + (out.blue - 1) * .35f) * 1.035f
        }
        out.glow = lerp(a.glow, b.glow)
        out.night = lerp(a.night, b.night)
        out.skyTop = mix(a.top, b.top, t)
        out.skyBottom = mix(a.bottom, b.bottom, t)
        out.far = mix(a.far, b.far, t)
        out.near = mix(a.near, b.near, t)
        out.ink = if (t < .5f) a.ink else b.ink
        val timeRim = mix(a.rim, b.rim, t)
        out.rim = if (accent == null) timeRim else mix(tintFrom(accent), timeRim, .15f)
        val dark = wall?.let { luminance(it) < .42f } ?: (out.night > .5f)
        // Con đen trên nền tối: viền sáng rõ và quầng mỏng tách khỏi nền.
        // Con trắng trên nền sáng: bóng đổ đậm hơn để không chìm.
        out.rimAlpha = when {
            darkDragon && dark -> .92f
            darkDragon -> .62f
            dark -> .45f
            else -> .3f
        }
        out.haloAlpha = when {
            darkDragon && dark -> .66f
            dark -> .3f
            else -> 0f
        }
        out.lift = if (darkDragon && dark) .035f else 0f
        out.halo = out.rim
        out.shadow = when {
            !darkDragon && !dark -> .46f
            !dark -> .36f
            else -> .5f
        }
    }
}
