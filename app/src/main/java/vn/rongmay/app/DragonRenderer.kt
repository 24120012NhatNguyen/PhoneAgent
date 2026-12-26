package vn.rongmay.app

import android.graphics.*
import kotlin.math.PI
import kotlin.math.sin

// Vẽ một con rồng: quầng sáng, bóng, thân uốn lưới, viền sáng, vân đêm, rồi mắt và mí.
// Đường vẽ không cấp phát: mọi Paint, Path, Matrix và bộ đệm dùng lại.
internal class DragonRenderer(private val density: Float) {
    private val body = Paint(Paint.FILTER_BITMAP_FLAG or Paint.ANTI_ALIAS_FLAG)
    private val rim = Paint(Paint.FILTER_BITMAP_FLAG)
    private val glow = Paint(Paint.FILTER_BITMAP_FLAG).apply { xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
    private val halo = Paint(Paint.FILTER_BITMAP_FLAG)
    private val shade = Paint(Paint.FILTER_BITMAP_FLAG)
    private val contact = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        shader = RadialGradient(0f, 0f, 1f, intArrayOf(0x8C000000.toInt(), 0x45000000, 0), floatArrayOf(0f, .55f, 1f), Shader.TileMode.CLAMP)
    }
    private val pupil = Paint(Paint.ANTI_ALIAS_FLAG)
    private val glint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.WHITE }
    private val lash = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND }
    private val ember = Paint(Paint.ANTI_ALIAS_FLAG).apply { xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
    private var emberColor = 0
    private val path = Path()
    private val matrix = Matrix()
    private val values = FloatArray(9).apply { this[8] = 1f }
    private val rect = RectF()
    private val weights = FloatArray(Rig.PARTS)
    private val p0 = FloatArray(2)
    private val p1 = FloatArray(2)
    private val p2 = FloatArray(2)

    private var tintKey = -1L
    private var rimKey = -1
    private var haloKey = -1
    private val colorMatrix = ColorMatrix()

    private fun prepare(light: Light) {
        val key = ((light.red * 255).toLong() shl 40) or ((light.green * 255).toLong() shl 20) or (light.blue * 255).toLong() or
            ((light.lift * 1000).toLong() shl 50)
        if (key != tintKey) {
            tintKey = key
            colorMatrix.setScale(light.red, light.green, light.blue, 1f)
            val values = colorMatrix.array
            values[4] = light.lift * 255
            values[9] = light.lift * 255
            values[14] = light.lift * 300
            val filter = ColorMatrixColorFilter(colorMatrix)
            body.colorFilter = filter
        }
        if (light.rim != rimKey) {
            rimKey = light.rim
            rim.colorFilter = PorterDuffColorFilter(light.rim or (0xFF shl 24), PorterDuff.Mode.SRC_IN)
        }
        if (light.halo != haloKey) {
            haloKey = light.halo
            halo.colorFilter = PorterDuffColorFilter(light.halo or (0xFF shl 24), PorterDuff.Mode.SRC_IN)
        }
        if (shade.colorFilter == null) shade.colorFilter = PorterDuffColorFilter(Color.BLACK, PorterDuff.Mode.SRC_IN)
    }

    // ground: mảnh đang ngồi trên gờ nên có bóng tiếp xúc dưới bàn chân.
    fun draw(canvas: Canvas, art: Art, posture: Posture, place: Placement, light: Light,
             seconds: Float, ground: Boolean, alpha: Float = 1f) {
        prepare(light)
        val spec = art.spec
        val rig = art.rig
        rig.mesh(posture, place, art.mesh)
        val a = (alpha * 255).toInt()

        // Quầng sáng và bóng đổ nằm sau lưng, lệch theo hướng sáng trên trái.
        canvas.save()
        values[0] = place.a; values[1] = place.b; values[2] = place.c
        values[3] = place.d; values[4] = place.e; values[5] = place.f
        matrix.setValues(values)
        rect.set(-art.blurPad, -art.blurPad, spec.width + art.blurPad, spec.height + art.blurPad)
        if (light.haloAlpha > 0f) {
            // Quầng nở rộng hơn dáng một chút, hai lớp mờ dần: ánh đèn chứ không phải viền dán.
            halo.alpha = (light.haloAlpha * a * .62f).toInt()
            canvas.save()
            canvas.concat(matrix)
            canvas.drawBitmap(art.blur, null, rect, halo)
            canvas.scale(1.09f, 1.09f, spec.width / 2f, spec.height / 2f)
            canvas.drawBitmap(art.blur, null, rect, halo)
            canvas.restore()
        }
        shade.alpha = (light.shadow * a * if (ground) .55f else 1f).toInt()
        canvas.translate(3.5f * density, 5f * density)
        canvas.concat(matrix)
        canvas.drawBitmap(art.blur, null, rect, shade)
        canvas.restore()

        if (ground) {
            val x = place.x(spec.anchorX, spec.anchorY)
            val y = place.y(spec.anchorX, spec.anchorY)
            val half = spec.width * kotlin.math.abs(place.a) * .30f
            contact.alpha = (a * (light.shadow + .3f)).toInt().coerceAtMost(255)
            canvas.save()
            canvas.translate(x, y - density)
            canvas.scale(half, 7f * density)
            canvas.drawCircle(0f, 0f, 1f, contact)
            canvas.restore()
        }

        body.alpha = a
        canvas.drawBitmapMesh(art.body, rig.cols, rig.rows, art.mesh, 0, null, 0, body)
        rim.alpha = (light.rimAlpha * a).toInt()
        canvas.drawBitmapMesh(art.rim, rig.cols, rig.rows, art.mesh, 0, null, 0, rim)
        val shine = art.glow
        if (shine != null && light.glow > 0f) {
            val pulse = .72f + .28f * sin(seconds * 2 * PI.toFloat() / 4.2f)
            glow.alpha = (light.glow * pulse * a).toInt()
            canvas.drawBitmapMesh(shine, rig.cols, rig.rows, art.mesh, 0, null, 0, glow)
        }
        for (i in spec.eyes.indices) eye(canvas, art, i, posture, place, light, a)
    }

    private fun eye(canvas: Canvas, art: Art, index: Int, posture: Posture, place: Placement, light: Light, alpha: Int) {
        val eye = art.spec.eyes[index]
        val rig = art.rig
        val r = eye.radius
        // Mắt đi theo lưới: lấy phép biến đổi cục bộ tại tâm mắt.
        rig.weightsAt(eye.x, eye.y, weights)
        rig.bend(posture, eye.x, eye.y, weights, 0, p0)
        rig.bend(posture, eye.x + r, eye.y, weights, 0, p1)
        rig.bend(posture, eye.x, eye.y + r, weights, 0, p2)
        val ox = place.x(p0[0], p0[1])
        val oy = place.y(p0[0], p0[1])
        values[0] = (place.x(p1[0], p1[1]) - ox) / r
        values[3] = (place.y(p1[0], p1[1]) - oy) / r
        values[1] = (place.x(p2[0], p2[1]) - ox) / r
        values[4] = (place.y(p2[0], p2[1]) - oy) / r
        values[2] = ox
        values[5] = oy
        matrix.setValues(values)
        canvas.save()
        canvas.concat(matrix)
        // Từ đây gốc là tâm mắt, đơn vị là điểm ảnh mảnh.
        val closed = posture.lid >= .97f
        if (!closed) {
            // Mắt luôn là điểm sáng nhất trên người nó, đêm càng rực.
            if (art.glow != null) {
                if (emberColor != eye.iris) {
                    emberColor = eye.iris
                    ember.shader = RadialGradient(0f, 0f, 1f, eye.iris, eye.iris and 0x00FFFFFF, Shader.TileMode.CLAMP)
                }
                ember.alpha = ((.14f + light.glow * .24f) * alpha).toInt()
                canvas.save()
                canvas.scale(r * .98f, r * .98f)
                canvas.drawCircle(0f, 0f, 1f, ember)
                canvas.restore()
            }
            val moves = art.glow != null
            if (moves) pupils(canvas, eye, posture, light, alpha)
        }
        if (posture.lid > .02f) lid(canvas, art, index, posture, light, alpha)
        canvas.restore()
    }

    private fun pupils(canvas: Canvas, eye: Eye, posture: Posture, light: Light, alpha: Int) {
        val r = eye.radius
        // Con ngươi trượt trong hốc, không bao giờ lọt ra ngoài tròng.
        val wide = eye.pupilRx * (posture.dilate * if (posture.dilate < 1f) posture.dilate else 1f).coerceIn(.35f, 1.3f)
        val tall = eye.pupilRy * posture.dilate.coerceIn(.9f, 1.14f)
        val reach = maxOf(0f, r - maxOf(wide, tall) * .92f)
        var x = eye.pupilX - eye.x + posture.gazeX * r * .26f
        var y = eye.pupilY - eye.y + posture.gazeY * r * .2f
        val far = kotlin.math.sqrt(x * x + y * y)
        if (far > reach && far > 0f) {
            x *= reach / far
            y *= reach / far
        }
        canvas.save()
        canvas.translate(x, y)
        canvas.rotate(eye.pupilRot)
        pupil.color = 0xFF07060A.toInt()
        pupil.alpha = (alpha * .42f).toInt()
        rect.set(-wide * 1.13f, -tall * 1.09f, wide * 1.13f, tall * 1.09f)
        canvas.drawOval(rect, pupil)
        pupil.alpha = alpha
        rect.set(-wide, -tall, wide, tall)
        canvas.drawOval(rect, pupil)
        canvas.restore()
        // Đốm sáng đứng theo nguồn sáng, chỉ xê nhẹ: mắt nhờ thế có hồn.
        val gx = x * .55f - r * .02f
        val gy = y * .55f - r * .40f
        glint.alpha = (alpha * (.96f - .2f * light.night)).toInt()
        canvas.drawCircle(gx, gy, r * .15f, glint)
        glint.alpha = (alpha * .55f).toInt()
        canvas.drawCircle(x - r * .22f, y + r * .24f, r * .065f, glint)
    }

    // Mí trên hạ xuống, mí dưới nhích lên, gặp nhau ở một nét cong.
    private fun lid(canvas: Canvas, art: Art, index: Int, posture: Posture, light: Light, alpha: Int) {
        val eye = art.spec.eyes[index]
        val r = eye.radius * 1.08f
        val t = posture.lid.coerceIn(0f, 1f)
        val roll = art.spec.faceRoll
        val endY = if (posture.happy) r * .22f else r * .06f
        val midY = if (posture.happy) -r * .34f else r * .52f
        val upperEnd = -r * .1f + (endY + r * .1f) * t
        val upperMid = -r * 1.7f + (midY + r * 1.7f) * t
        val lowerEnd = r * .5f + (endY - r * .5f) * t
        val lowerMid = r * 1.7f + (midY - r * 1.7f) * t
        body.alpha = alpha
        canvas.save()
        canvas.rotate(roll)
        path.rewind()
        if (t >= .97f) {
            path.addCircle(0f, 0f, r * 1.3f, Path.Direction.CW)
        } else {
            path.moveTo(-r * 1.4f, -r * 1.6f)
            path.lineTo(r * 1.4f, -r * 1.6f)
            path.lineTo(r * 1.4f, upperEnd)
            path.quadTo(0f, upperMid, -r * 1.4f, upperEnd)
            path.close()
            path.moveTo(-r * 1.4f, r * 1.6f)
            path.lineTo(-r * 1.4f, lowerEnd)
            path.quadTo(0f, lowerMid, r * 1.4f, lowerEnd)
            path.lineTo(r * 1.4f, r * 1.6f)
            path.close()
        }
        canvas.clipPath(path)
        canvas.rotate(-roll)
        val half = eye.lidSize / 2
        rect.set(-half, -half, half, half)
        canvas.drawBitmap(art.lids[index], null, rect, body)
        canvas.restore()
        canvas.save()
        canvas.rotate(roll)
        path.rewind()
        path.moveTo(-r * .86f, upperEnd * .9f)
        path.quadTo(0f, upperMid * .94f, r * .86f, upperEnd * .9f)
        // Nét khép đậm, kèm gờ sáng ngay trên: da đen mới thấy được mắt đang cười.
        lash.strokeWidth = r * (.11f + .07f * t)
        lash.color = light.rim or (0xFF shl 24)
        lash.alpha = (alpha * .5f * t).toInt()
        canvas.save()
        canvas.translate(0f, -lash.strokeWidth * .8f)
        canvas.drawPath(path, lash)
        canvas.restore()
        lash.color = 0xFF0E080A.toInt()
        lash.alpha = (alpha * (.45f + .55f * t)).toInt()
        canvas.drawPath(path, lash)
        canvas.restore()
    }
}
