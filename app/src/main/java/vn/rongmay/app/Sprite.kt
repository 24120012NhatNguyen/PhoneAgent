package vn.rongmay.app

// Khai báo một mảnh hình cắt từ tranh đã duyệt. Toạ độ tính bằng điểm ảnh của mảnh.
// art/roi/build_sprites.py sinh ra, SpriteStore đọc.
internal enum class Part { HEAD, EAR_L, EAR_R, WING_L, WING_R, TAIL, CHEST }

// Vùng elip chịu khớp và trục quay của khớp.
internal class Joint(
    val part: Part, val cx: Float, val cy: Float, val rx: Float, val ry: Float,
    val pivotX: Float, val pivotY: Float
)

internal class Eye(
    val x: Float, val y: Float, val rx: Float, val ry: Float,
    val pupilX: Float, val pupilY: Float, val pupilRx: Float, val pupilRy: Float, val pupilRot: Float,
    val lidX: Float, val lidY: Float, val lidSize: Float, val iris: Int
) {
    val radius get() = (rx + ry) / 2
}

internal class SpriteSpec(
    val name: String, val width: Int, val height: Int,
    // Điểm tựa vào chỗ đứng: chân ngồi trên gờ, hoặc cột mép màn khi bám.
    val anchorX: Float, val anchorY: Float,
    // Chiều cao dùng để quy đổi cỡ dp, bỏ phần đuôi rủ dưới gờ.
    val tall: Int, val joints: List<Joint>, val eyes: List<Eye>
) {
    // Đầu nghiêng trong tranh: mí mắt phải nghiêng theo.
    val faceRoll: Float
        get() = if (eyes.size < 2) 0f else
            Math.toDegrees(kotlin.math.atan2((eyes[1].y - eyes[0].y).toDouble(), (eyes[1].x - eyes[0].x).toDouble())).toFloat()
}
