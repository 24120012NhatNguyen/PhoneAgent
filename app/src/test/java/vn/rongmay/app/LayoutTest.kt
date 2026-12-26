package vn.rongmay.app

import kotlin.test.*

class LayoutTest {
    // Màn 1080 px, dải Back 74 px mỗi bên, cửa sổ 128 px.
    private fun excluded(x: Int, from: Int, to: Int, leftEnd: Int = 74, rightStart: Int = 1006): IntRange =
        Layout.gestureStart(x, from, leftEnd, rightStart) until Layout.gestureEnd(x, from, to, leftEnd)

    @Test fun exclusionIsExactlyTheTouchPartInsideEachBackStrip() {
        // Đậu mép phải: vùng chạm [0, 119), tâm thú ở cột 64 phải được che.
        assertEquals(54 until 119, excluded(952, 0, 119))
        assertEquals(9 until 74, excluded(0, 9, 128))
        assertEquals(106 until 119, excluded(900, 0, 119))
        assertEquals(9 until 14, excluded(60, 9, 128))
    }

    @Test fun nothingIsExcludedAwayFromTheStripsOrWithoutThem() {
        assertTrue(excluded(500, 0, 128).isEmpty())
        assertTrue(excluded(887, 0, 119).isEmpty())
        assertTrue(excluded(74, 0, 128).isEmpty())
        assertTrue(excluded(952, 0, 119, 0, 1080).isEmpty())
        assertTrue(excluded(0, 9, 128, 0, 1080).isEmpty())
    }

    @Test fun unknownStripWidthExcludesTheWholeTouchArea() {
        for (x in listOf(0, 500, 952)) assertEquals(0 until 119, excluded(x, 0, 119, 1080, 1080))
    }

    @Test fun stanceFollowsWhereItRests() {
        fun of(phase: Phase, edge: Edge, compact: Boolean = false, sleepy: Boolean = false) =
            Layout.stance(phase, edge, compact, sleepy, Stance.CLING)
        assertEquals(Stance.CLING, of(Phase.PERCH, Edge.LEFT))
        assertEquals(Stance.CLING, of(Phase.PERCH, Edge.RIGHT))
        assertEquals(Stance.HANG, of(Phase.PERCH, Edge.TOP))
        assertEquals(Stance.SIT, of(Phase.PERCH, Edge.BOTTOM))
        assertEquals(Stance.SLEEP, of(Phase.PERCH, Edge.BOTTOM, sleepy = true))
        assertEquals(Stance.PEEK, of(Phase.PERCH, Edge.RIGHT, compact = true))
        assertEquals(Stance.FLY, of(Phase.DRAG, Edge.LEFT))
        assertEquals(Stance.WALK, of(Phase.RUN, Edge.BOTTOM))
        // Ngón vừa đặt xuống thì chưa đổi dáng.
        assertEquals(Stance.CLING, of(Phase.HELD, Edge.BOTTOM))
    }

    @Test fun restingSizesStayInTheAgreedRange() {
        for (stance in listOf(Stance.SIT, Stance.SLEEP, Stance.CLING, Stance.HANG, Stance.WALK)) {
            for (dark in listOf(true, false)) assertTrue(Layout.size(stance, dark) in 72f..110f, "$stance $dark")
        }
        assertTrue(Layout.size(Stance.PEEK, true) in 38f..46f)
    }

    private val cling = SpriteSpec("cling", 200, 400, 0f, 160f, 400, emptyList(), emptyList())
    private val sit = SpriteSpec("sit", 400, 400, 200f, 340f, 340, emptyList(), emptyList())

    private fun place(spec: SpriteSpec, stance: Stance, edge: Edge, cx: Float, cy: Float, left: Boolean = false): Pair<Box, Placement> {
        val box = Box()
        val place = Placement()
        val facing = Layout.facing(stance, edge, false, left)
        Layout.place(spec, stance, edge, facing, .5f, 0, 100, 1080, 2300, cx, cy, 30, true, box, place)
        return box to place
    }

    // Bám cạnh nào thì cột mép của mảnh phải trùng đúng cạnh đó.
    @Test fun huggingSpriteTouchesItsEdgeExactly() {
        for (edge in Edge.entries) {
            val (box, place) = place(cling, Stance.CLING, edge, 540f, 1200f)
            for (row in listOf(0f, 160f, 400f)) {
                val x = box.x + place.x(0f, row)
                val y = box.y + place.y(0f, row)
                when (edge) {
                    Edge.LEFT -> assertEquals(0f, x, .5f)
                    Edge.RIGHT -> assertEquals(1080f, x, .5f)
                    Edge.TOP -> assertEquals(100f, y, .5f)
                    Edge.BOTTOM -> assertEquals(2300f, y, .5f)
                }
            }
            // Cả mảnh nằm trong cửa sổ.
            for (px in listOf(0f, 200f)) for (py in listOf(0f, 400f)) {
                assertTrue(place.x(px, py) in -.5f..box.width + .5f, "$edge")
                assertTrue(place.y(px, py) in -.5f..box.height + .5f, "$edge")
            }
        }
    }

    @Test fun sittingPutsItsFeetOnTheLedgeAndLooksInward() {
        for (left in listOf(true, false)) {
            val (box, place) = place(sit, Stance.SIT, Edge.BOTTOM, if (left) 40f else 1040f, 2270f, left)
            assertEquals(2300f, box.y + place.y(sit.anchorX, sit.anchorY), 1f)
            assertEquals(left, place.a < 0)
            // Đuôi được rủ dưới gờ nhưng thân không tràn ngang khỏi màn quá lề trong suốt.
            assertTrue(box.x >= -30 && box.x + box.width <= 1110)
        }
    }

    // Treo ngược: bàn chân đúng mép trên, đầu chúc xuống, đuôi được vượt lên trên mép.
    @Test fun hangingGripsTheTopEdgeUpsideDown() {
        val (box, place) = place(sit, Stance.HANG, Edge.TOP, 540f, 120f)
        assertEquals(100f, box.y + place.y(sit.anchorX, sit.anchorY), 1f)
        assertTrue(place.y(sit.anchorX, 0f) > place.y(sit.anchorX, sit.anchorY))
        assertTrue(box.y < 100)
    }

    @Test fun inverseReturnsSpritePoint() {
        val (_, place) = place(cling, Stance.PEEK, Edge.TOP, 500f, 120f)
        val out = FloatArray(2)
        place.inverse(place.x(50f, 70f), place.y(50f, 70f), out)
        assertEquals(50f, out[0], .01f)
        assertEquals(70f, out[1], .01f)
    }
}
