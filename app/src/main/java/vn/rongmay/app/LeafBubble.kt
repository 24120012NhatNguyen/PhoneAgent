package vn.rongmay.app

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.*
import android.os.Build
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.view.WindowManager.LayoutParams
import android.view.animation.OvershootInterpolator
import kotlin.math.ceil

// Lời của nó: một dòng ngắn trên chiếc lá, mọc từ phía con rồng rồi tan.
// Vẽ được trong cửa sổ riêng (ngoài Tổ) lẫn ngay trên mặt vẽ của Tổ.
internal class Leaf(private val density: Float, textSize: Float) {
    private val text = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xFF20382C.toInt()
        this.textSize = textSize
        typeface = Typeface.create(Typeface.SERIF, Typeface.ITALIC)
    }
    private val blade = Paint(Paint.ANTI_ALIAS_FLAG)
    private val vein = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = .9f * density
        color = 0x52436B50
        strokeCap = Paint.Cap.ROUND
    }
    private val edge = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 1f * density
        color = 0x66FFFFFF
    }
    private val path = Path()
    private val veins = Path()
    private var words = ""
    private var stemLeft = true
    var width = 0f
        private set
    var height = 0f
        private set

    fun set(line: String, stemAtLeft: Boolean) {
        words = line
        stemLeft = stemAtLeft
        width = text.measureText(line) + 46f * density
        height = text.textSize + 26f * density
        val w = width
        val h = height
        val mid = h / 2
        val stem = 8f * density
        // Lá bầu ở phía cuống, thuôn nhọn ở đầu.
        path.rewind()
        path.moveTo(stem, mid)
        path.cubicTo(stem + w * .04f, -h * .1f, w * .62f, -h * .12f, w * .84f, mid - h * .3f)
        path.quadTo(w * .93f, mid - h * .18f, w, mid - h * .14f)
        path.cubicTo(w * .9f, mid + h * .02f, w * .76f, h * 1.12f, w * .44f, h * 1.04f)
        path.cubicTo(w * .2f, h * 1.02f, stem + w * .03f, mid + h * .22f, stem, mid)
        path.close()
        blade.shader = LinearGradient(0f, 0f, w * .25f, h, 0xFFF1F7D8.toInt(), 0xFFAFD3A2.toInt(), Shader.TileMode.CLAMP)
        // Gân chỉ nằm ngoài vùng chữ: cuống, chóp, và vài nhánh ngắn men mép dưới.
        veins.rewind()
        veins.moveTo(0f, mid)
        veins.quadTo(stem, mid, stem + 9f * density, mid + h * .04f)
        veins.moveTo(w - 17f * density, mid - h * .04f)
        veins.quadTo(w - 11f * density, mid - h * .1f, w - 5f * density, mid - h * .12f)
        for (i in 0..3) {
            val x = stem + w * (.14f + .19f * i)
            veins.moveTo(x, mid + h * .34f)
            veins.quadTo(x + 6f * density, mid + h * .37f, x + 11f * density, mid + h * .45f)
        }
    }

    // (x, y) là góc trên trái của lá. grow 0..1 mọc ra từ cuống.
    fun draw(canvas: Canvas, x: Float, y: Float, grow: Float, alpha: Float) {
        val mid = height / 2
        canvas.save()
        canvas.translate(x, y)
        val pivot = if (stemLeft) 0f else width
        canvas.scale(grow, grow, pivot, mid)
        canvas.rotate((1 - grow) * if (stemLeft) -18f else 18f, pivot, mid)
        canvas.save()
        if (!stemLeft) canvas.scale(-1f, 1f, width / 2, mid)
        val a = (alpha * 255).toInt()
        blade.alpha = a
        blade.setShadowLayer(7f * density, 0f, 3f * density, (a / 3) shl 24)
        canvas.drawPath(path, blade)
        edge.alpha = (a * .55f).toInt()
        canvas.drawPath(path, edge)
        vein.alpha = (a * .34f).toInt()
        canvas.drawPath(veins, vein)
        canvas.restore()
        text.alpha = a
        val tx = (width - text.measureText(words)) / 2 + if (stemLeft) 2f * density else -2f * density
        // Nền chữ hơi sáng để gân không cắt qua nét.
        text.setShadowLayer(3f * density, 0f, 0f, 0xFFEAF3D2.toInt())
        canvas.drawText(words, tx, mid - (text.ascent() + text.descent()) / 2, text)
        canvas.restore()
    }
}

internal class LeafBubble(context: Context, private val wm: WindowManager) : View(context) {
    private val density = resources.displayMetrics.density
    private val leaf = Leaf(density, 15f * resources.displayMetrics.scaledDensity)
    private val pad = (10 * density).toInt()
    private var grow = 0f
    private var fade = 1f
    private var shown = false
    private var animator: ValueAnimator? = null
    private val leave = Runnable { fadeOut() }
    private val params = LayoutParams(
        1, 1, LayoutParams.TYPE_APPLICATION_OVERLAY,
        LayoutParams.FLAG_NOT_FOCUSABLE or LayoutParams.FLAG_NOT_TOUCHABLE or LayoutParams.FLAG_LAYOUT_IN_SCREEN,
        PixelFormat.TRANSLUCENT
    ).apply {
        title = "RongMayLeaf"
        gravity = Gravity.TOP or Gravity.LEFT
        // Cửa sổ không nhận chạm phải dưới 0,8 để Android 12 trở lên cho chạm xuyên qua.
        alpha = .8f
        if (Build.VERSION.SDK_INT >= 30) fitInsetsTypes = 0
    }

    // (x, y): chỗ cuống lá. Lá vươn về phía còn rộng.
    fun say(line: String, x: Int, y: Int, toRight: Boolean, left: Int, top: Int, right: Int) {
        leaf.set(line, toRight)
        params.width = ceil(leaf.width).toInt() + pad * 2
        params.height = ceil(leaf.height).toInt() + pad * 2
        params.x = (if (toRight) x - pad else x - params.width + pad).coerceIn(left, maxOf(left, right - params.width))
        params.y = (y - params.height / 2).coerceAtLeast(top)
        removeCallbacks(leave)
        animator?.cancel()
        fade = 1f
        if (shown) wm.updateViewLayout(this, params) else wm.addView(this, params)
        shown = true
        animator = ValueAnimator.ofFloat(.2f, 1f).apply {
            duration = 340
            interpolator = OvershootInterpolator(2.2f)
            addUpdateListener { grow = it.animatedValue as Float; invalidate() }
            start()
        }
        grow = if (ValueAnimator.areAnimatorsEnabled()) .2f else 1f
        announceForAccessibility(line)
        postDelayed(leave, 2800)
    }

    private fun fadeOut() {
        animator?.cancel()
        animator = ValueAnimator.ofFloat(1f, 0f).apply {
            duration = 420
            addUpdateListener {
                fade = it.animatedValue as Float
                invalidate()
                if (fade == 0f) dismiss()
            }
            start()
        }
    }

    fun dismiss() {
        removeCallbacks(leave)
        animator?.cancel()
        animator = null
        if (shown) {
            shown = false
            wm.removeViewImmediate(this)
        }
    }

    override fun onDraw(canvas: Canvas) {
        leaf.draw(canvas, pad.toFloat(), pad.toFloat(), grow, fade)
    }
}
