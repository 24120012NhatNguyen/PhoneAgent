package vn.rongmay.core.path

import java.io.File
import kotlin.math.*
import kotlin.test.Test

private const val INK = "#183351"
private const val TEAL = "#007d74"
private const val ORANGE = "#cb5219"
private const val VIOLET = "#7145bf"
private const val BLUE = "#2762b6"
private const val PAPER = "#f7f8f5"

private fun n(v: Double) = (v * 100).roundToInt() / 100.0
private fun color(phase: ActionPhase) = when (phase) {
    ActionPhase.LAUNCH -> ORANGE
    ActionPhase.FLY -> VIOLET
    ActionPhase.RETRACT -> BLUE
    ActionPhase.LAND -> "#ad3263"
    else -> TEAL
}

private class Card(val spec: SurfaceSpec) {
    private val loop = buildLoop(spec)
    private val text = StringBuilder()
    private val run = loop.fling(0, 32.0, 920.0)
    private val jump = run.legs.first { it.phase == ActionPhase.LAUNCH }
    private val frames = (0..run.durationNanos step 16_000_000L).map { t ->
        MutableRouteSample().also { check(run.sample(t, it)) }
    }
    private fun svg(line: String) { text.appendLine(line) }

    private fun label(x: Int, y: Int, value: String, size: Int = 15, color: String = INK, weight: Int = 400) =
        svg("""<text x="$x" y="$y" font-size="$size" font-weight="$weight" fill="$color">$value</text>""")

    private fun point(x: Double, y: Double, radius: Double, fill: String) =
        svg("""<circle cx="${n(x)}" cy="${n(y)}" r="${n(radius)}" fill="$fill"/>""")

    private fun rect(x: Double, y: Double, w: Double, h: Double, fill: String, extra: String = "") =
        svg("""<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}" fill="$fill" $extra/>""")

    private fun path(): String = buildString {
        append("M${n(loop.parts.first().x)} ${n(loop.parts.first().y)}")
        for (p in loop.parts) {
            val r = n(abs(p.radius))
            append(if (r == 0.0) " L" else " A$r $r 0 0 ${if (p.radius > 0) 1 else 0} ")
            append("${n(p.endX)} ${n(p.endY)}")
        }
        append(" Z")
    }

    private fun overview() = with(spec) {
        val scale = min(382 / width, 474 / height)
        val x = n(251 - width * scale / 2)
        val y = n(365 - height * scale / 2)
        svg("""<g transform="translate($x $y) scale($scale)">""")
        val w = width
        val h = height
        val (a, b, c, d) = corners
        val outline = "M$a 0 H${w-b} Q$w 0 $w $b V${h-c} Q$w $h ${w-c} $h H$d Q0 $h 0 ${h-d} V$a Q0 0 $a 0Z"
        svg("""<path d="$outline" fill="#e1e7ec" stroke="$INK" stroke-width="${n(3/scale)}"/>""")
        svg("""<clipPath id="screen"><path d="$outline"/></clipPath><g clip-path="url(#screen)">""")
        val m = petRadius + padding
        fun inset(sys: Double, g: Double, r: Double) = m + max(max(sys, g), (1 - sqrt(.5)) * r)
        val s = systemInsets
        val g = gestureInsets
        val left = inset(s.left, g.left, max(a, d))
        val right = w - inset(s.right, g.right, max(b, c))
        val top = inset(s.top, g.top, max(a, b))
        val bottom = h - inset(s.bottom, g.bottom, max(c, d))
        val ime = keyboard.bounds ?: RectDp(0.0, keyboard.top!!, w, h)
        rect(left, top, right-left, bottom-top, "#c1ece1")
        for (r in cutouts.map { it.bounds } + ime) {
            if (r.bottom == r.top) continue
            rect(r.left-m, r.top-m, r.right-r.left+2*m, r.bottom-r.top+2*m, "#e1e7ec")
            rect(r.left, r.top, r.right-r.left, r.bottom-r.top, if (r == ime) "#afbccc" else INK)
            if (r == ime) {
                for (i in 1..3) rect(r.left + 12, r.top + (r.bottom-r.top)*i/4, r.right-r.left-24, 6.0, "#e1e7ec")
            }
        }
        svg("""<path d="${path()}" fill="none" stroke="$INK" stroke-width="${n(1.9/scale)}"/>""")
        val bounds = FrameBounds()
        val pose = MutableRouteSample()
        loop.sampleAt(loop.distanceAt(EdgeLocation(3, .35)), pose)
        loop.bounds(pose, bounds)
        with(bounds.draw) { rect(this.left, this.top, this.right-this.left, this.bottom-this.top, "white", """stroke="$INK" stroke-width="2" """) }
        with(bounds.touch) { rect(this.left, this.top, this.right-this.left, this.bottom-this.top, "#f7be4c") }
        for (p in frames) point(p.x, p.y, 2.7 / scale, color(p.phase))
        point(frames.first().x, frames.first().y, 5.0/scale, INK)
        svg("</g></g>")
    }

    private fun closeUp() {
        val focus = frames.filterIndexed { i, _ -> i*.016 in (jump.startTime-.155)..(jump.endTime+.14) }
        val l = focus.minOf { it.x }
        val r = focus.maxOf { it.x }
        val t = focus.minOf { it.y }
        val b = focus.maxOf { it.y }
        val scale = min(407 / (r-l), 214 / (b-t))
        fun x(p: MutableRouteSample) = n(756 + (p.x - (l+r)/2) * scale)
        fun y(p: MutableRouteSample) = n(308 + (p.y - (t+b)/2) * scale)
        val points = focus.joinToString(" ") { "${x(it)},${y(it)}" }
        svg("""<polyline points="$points" stroke="#b1bdc8" stroke-width="1.5" fill="none"/>""")
        focus.forEach { point(x(it), y(it), 3.8, color(it.phase)) }
        val start = focus.first()
        point(x(start), y(start), 6.0, INK)
        label(x(start).toInt()-27, y(start).toInt()+6, if (y(focus[1]) < y(start) - 2) "↑" else "→", 21, INK, 700)
        label(534, 486, "Tốc độ dọc đường", 17, INK, 700)
        label(879, 486, "dp/giây", 14)
        for (v in listOf(0, 500, 1000)) {
            val row = 606 - v / 10
            label(532, row + 4, "$v", 12)
            svg("""<path d="M576 $row H974" stroke="#d7e1e5"/>""")
        }
        val chart = focus.mapIndexed { i,p -> "${n(576 + i * 398.0 / focus.lastIndex)},${n(606 - abs(p.velocityDpPerSecond)/10)}" }
        for (i in 1..chart.lastIndex) {
            svg("""<polyline points="${chart[i-1]} ${chart[i]}" stroke="${color(focus[i].phase)}" stroke-linecap="round" stroke-width="3"/>""")
        }
        label(576, 628, "0 ms", 13)
        label(919, 628, "${16*focus.lastIndex} ms", 13)
    }

    fun render(number: String, title: String): String {
        svg("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 732" width="1040" height="732" font-family="DejaVu Sans, sans-serif">""")
        svg("<title>$title · Hất qua góc phải trên</title>")
        rect(0.0, 0.0, 1040.0, 732.0, PAPER)
        label(42, 41, "RỒNG MÂY    /    ĐƯỜNG CHẠY     $number   ·   12", 14, TEAL, 700)
        label(42, 84, title, 29, INK, 700)
        label(717, 80, "${spec.width.toInt()} × ${spec.height.toInt()} dp     •     ${loop.totalLengthDp.roundToInt()} dp / vòng", 16)
        rect(28.0, 108.0, 446.0, 547.0, "white", """rx="21" """)
        rect(492.0, 108.0, 520.0, 547.0, "white", """rx="21" """)
        overview()
        rect(74.0, 620.0, 14.0, 14.0, "#a4e3d3")
        label(96, 633, "Vùng an toàn của tâm", 14)
        rect(294.0, 620.0, 14.0, 14.0, "#f7be4c")
        label(316, 633, "Vùng chạm", 14)
        label(534, 151, "Qua góc phải trên", 20, INK, 700)
        label(802, 151, "Mỗi chấm 16 ms", 16, TEAL)
        closeUp()
        listOf(TEAL to "Chạy", BLUE to "Thu chân", ORANGE to "Bật", "#ad3263" to "Đáp", VIOLET to "Bay").forEachIndexed { i, (c, name) ->
            point(75.0 + i*154, 693.0, 6.0, c)
            label(90 + i*154, 698, name, 15)
        }
        label(809, 698, "Hất đầu 920 dp/giây", 15, INK, 700)
        svg("</svg>")
        return text.toString()
    }
}

class GalleryTest {
    @Test fun twelveScreens() {
        val keyboard = RectDp(275.0, 340.0, 550.0, 570.0)
        val cases = listOf(
            "Màn dọc" to screen(390.0, 844.0),
            "Góc vuông" to screen(360.0, 740.0).copy(corners = CornerRadiiDp(0.0,0.0,0.0,0.0)),
            "Bay qua tai thỏ" to screen(480.0, 840.0, RectDp(180.0,0.0,300.0,55.0)),
            "Men theo khe sâu" to screen(480.0, 840.0, RectDp(180.0,0.0,300.0,150.0)),
            "Hai lỗ camera" to screen(540.0, 860.0, RectDp(190.0,20.0,209.0,46.0),RectDp(280.0,20.0,299.0,46.0)),
            "Bàn phím nửa màn" to screen(412.0, 900.0).copy(keyboard=KeyboardDp(450.0)),
            "Bàn phím nổi" to screen(600.0, 760.0).copy(keyboard=KeyboardDp(keyboard.top,keyboard)),
            "Bản lề dọc" to screen(900.0, 760.0, RectDp(427.0,0.0,449.0,760.0)),
            "Màn vuông" to screen(540.0, 540.0),
            "Bốn góc khác nhau" to screen(420.0, 800.0).copy(corners=CornerRadiiDp(132.0,68.0,24.0,96.0)),
            "Màn ngang" to screen(840.0, 390.0, RectDp(0.0,155.0,48.0,235.0)),
            "Màn siêu dài" to screen(380.0, 1440.0)
        )
        val dir = File("xem")
        check(dir.isDirectory || dir.mkdir())
        cases.forEachIndexed { i, (title, spec) ->
            val number = (i + 1).toString().padStart(2, '0')
            val output = File(dir, "$number.svg")
            val svg = Card(spec).render(number, title)
            check("NaN" !in svg && "Infinity" !in svg)
            if (!output.exists() || output.readText() != svg) output.writeText(svg)
        }
    }
}
