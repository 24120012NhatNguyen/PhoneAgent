package vn.rongmay.app

// Chỗ đứng quyết định dáng, cỡ, và cửa sổ nằm đâu. Thuần số, kiểm được trên JVM.
// Mọi giá trị là điểm ảnh màn hình, trừ cỡ khai bằng dp.

internal enum class Facing { AS_DRAWN, MIRRORED, FROM_TOP, FROM_BOTTOM, UPSIDE_DOWN }

internal class Box {
    var x = 0
    var y = 0
    var width = 0
    var height = 0
}

internal object Layout {
    fun stance(phase: Phase, edge: Edge, compact: Boolean, sleepy: Boolean, previous: Stance): Stance = when (phase) {
        // Ngón vừa đặt xuống: giữ nguyên dáng, đừng giật sang dáng bay khi mới chạm.
        Phase.HELD, Phase.FADE -> previous
        Phase.DRAG, Phase.DOCK, Phase.CORNER -> Stance.FLY
        Phase.RUN -> if (edge == Edge.BOTTOM) Stance.WALK else Stance.FLY
        Phase.PERCH -> when {
            compact -> Stance.PEEK
            edge == Edge.LEFT || edge == Edge.RIGHT -> Stance.CLING
            edge == Edge.TOP -> Stance.HANG
            sleepy -> Stance.SLEEP
            else -> Stance.SIT
        }
    }

    fun sprite(stance: Stance, dark: Boolean): String {
        val pose = when (stance) {
            Stance.SIT -> "sit"
            Stance.SLEEP -> "sleep"
            Stance.FLY -> "fly"
            Stance.WALK -> "walk"
            Stance.CLING -> "cling"
            // Treo ngược dưới thanh trạng thái: chính dáng ngồi, lộn đầu xuống.
            Stance.HANG -> "sit"
            Stance.PEEK -> "peek"
        }
        return pose + if (dark) "-black" else "-white"
    }

    // Chiều cao con vật theo dp: nghỉ 72–110, gọn 40.
    fun size(stance: Stance, dark: Boolean): Float = when (stance) {
        Stance.SIT -> 104f
        Stance.SLEEP -> 78f
        Stance.FLY -> 104f
        Stance.WALK -> 86f
        Stance.CLING -> if (dark) 110f else 98f
        Stance.HANG -> 92f
        Stance.PEEK -> 42f
    }

    fun facing(stance: Stance, edge: Edge, movingRight: Boolean, leftHalf: Boolean): Facing = when (stance) {
        Stance.HANG -> Facing.UPSIDE_DOWN
        Stance.CLING, Stance.PEEK -> when (edge) {
            Edge.LEFT -> Facing.AS_DRAWN
            Edge.RIGHT -> Facing.MIRRORED
            Edge.TOP -> Facing.FROM_TOP
            Edge.BOTTOM -> Facing.FROM_BOTTOM
        }
        // Tranh ngồi và đi nhìn sang trái: ở nửa trái thì quay mặt vào giữa màn.
        Stance.SIT, Stance.SLEEP -> if (leftHalf) Facing.MIRRORED else Facing.AS_DRAWN
        Stance.FLY, Stance.WALK -> if (movingRight) Facing.MIRRORED else Facing.AS_DRAWN
    }

    // Đặt cửa sổ và phép chiếu mảnh vào cửa sổ. area là vùng thú được đứng,
    // (cx, cy) là tâm do đường chạy tính. margin chừa chỗ cho bóng và cử động.
    fun place(
        spec: SpriteSpec, stance: Stance, edge: Edge, facing: Facing, scale: Float,
        left: Int, top: Int, right: Int, bottom: Int, cx: Float, cy: Float,
        margin: Int, perched: Boolean, out: Box, place: Placement
    ) {
        val w = spec.width * scale
        val h = spec.height * scale
        val turned = facing == Facing.FROM_TOP || facing == Facing.FROM_BOTTOM
        val bodyW = if (turned) h else w
        val bodyH = if (turned) w else h
        val hugging = stance == Stance.CLING || stance == Stance.PEEK
        var padL = margin
        var padT = margin
        var padR = margin
        var padB = margin
        if (perched && hugging) when (edge) {
            Edge.LEFT -> padL = 0
            Edge.RIGHT -> padR = 0
            Edge.TOP -> padT = 0
            Edge.BOTTOM -> padB = 0
        }
        out.width = kotlin.math.ceil(bodyW).toInt() + padL + padR
        out.height = kotlin.math.ceil(bodyH).toInt() + padT + padB
        place.b = 0f
        place.d = 0f
        place.c = padL.toFloat()
        place.f = padT.toFloat()
        when (facing) {
            Facing.AS_DRAWN -> { place.a = scale; place.e = scale }
            Facing.MIRRORED -> { place.a = -scale; place.e = scale; place.c += w }
            Facing.FROM_TOP -> { place.a = 0f; place.b = -scale; place.c += h; place.d = scale; place.e = 0f }
            Facing.FROM_BOTTOM -> { place.a = 0f; place.b = scale; place.d = -scale; place.e = 0f; place.f += w }
            Facing.UPSIDE_DOWN -> { place.a = -scale; place.e = -scale; place.c += w; place.f += h }
        }
        // Bám mép thì rìa mảnh phải trùng đúng rìa cửa sổ, không lệch phần lẻ.
        if (perched && hugging) {
            if (edge == Edge.RIGHT) place.c = out.width.toFloat() + if (facing == Facing.MIRRORED) 0f else -w
            if (edge == Edge.BOTTOM) place.f = out.height.toFloat()
            if (edge == Edge.TOP) place.c = padL + h
        }
        val anchorX = place.x(spec.anchorX, spec.anchorY)
        val anchorY = place.y(spec.anchorX, spec.anchorY)
        var x = cx - out.width / 2f
        var y = cy - out.height / 2f
        if (perched) when {
            hugging && edge == Edge.LEFT -> { x = left.toFloat(); y = cy - anchorY }
            hugging && edge == Edge.RIGHT -> { x = (right - out.width).toFloat(); y = cy - anchorY }
            hugging && edge == Edge.TOP -> y = top.toFloat()
            hugging -> y = (bottom - out.height).toFloat()
            // Treo: bàn chân bấu mép trên, đuôi vắt lên sau thanh trạng thái.
            stance == Stance.HANG -> { x = cx - anchorX; y = top - anchorY }
            // Ngồi trên gờ: bàn chân đúng mép, đuôi lá rủ xuống dưới.
            else -> { x = cx - anchorX; y = bottom - anchorY }
        }
        val slackX = if (perched && !hugging) margin else 0
        out.x = x.toInt().coerceIn(left - slackX, maxOf(left - slackX, right - out.width + slackX))
        val lowest = if (perched && !hugging) bottom - anchorY.toInt() else bottom - out.height
        val highest = if (perched && stance == Stance.HANG) top - anchorY.toInt() else top
        out.y = y.toInt().coerceIn(highest, maxOf(highest, lowest))
    }

    // Phần [from, to) của cửa sổ đặt tại x rơi vào dải Back, tọa độ trong cửa sổ.
    // Dải trái kết thúc ở leftEnd, dải phải bắt đầu ở rightStart. Không giao thì
    // start >= end. Tách hai hàm để khỏi cấp phát trong đường vẽ.
    fun gestureStart(x: Int, from: Int, leftEnd: Int, rightStart: Int): Int =
        if (x + from < leftEnd) from else maxOf(from, rightStart - x)

    fun gestureEnd(x: Int, from: Int, to: Int, leftEnd: Int): Int =
        if (x + from < leftEnd) minOf(to, leftEnd - x) else to
}
