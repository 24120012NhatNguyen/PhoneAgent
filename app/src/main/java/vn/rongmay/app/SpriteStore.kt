package vn.rongmay.app

import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.Executors
import kotlin.math.ceil
import kotlin.math.roundToInt

// Một mảnh đã nạp ở đúng cỡ đang vẽ, cùng mọi lớp tính sẵn để lúc vẽ không cấp phát.
internal class Art(
    val spec: SpriteSpec, val body: Bitmap, val rim: Bitmap, val blur: Bitmap,
    val blurPad: Float, val glow: Bitmap?, val lids: List<Bitmap>, val rig: Rig,
    // Điểm ảnh trên đơn vị mảnh của hình body.
    val ratio: Float
) {
    val mesh = FloatArray(rig.vertexFloats)

    fun alphaAt(x: Float, y: Float): Int {
        val px = (x * ratio).toInt()
        val py = (y * ratio).toInt()
        if (px < 0 || py < 0 || px >= body.width || py >= body.height) return 0
        return Color.alpha(body.getPixel(px, py))
    }
}

internal class SpriteStore(private val assets: AssetManager) {
    private val specs: Map<String, SpriteSpec> by lazy { parse(read("sprites.json").decodeToString()) }
    // Đủ cho một bộ da đủ dáng ở một cỡ. Quá thì bỏ mảnh lâu không dùng.
    private val cache = object : LinkedHashMap<String, Art>(16, .75f, true) {
        override fun removeEldestEntry(eldest: Map.Entry<String, Art>) = size > 9
    }

    private val worker = Executors.newSingleThreadExecutor()

    private fun read(file: String) = assets.open("pet/$file").use { it.readBytes() }

    fun spec(name: String): SpriteSpec = checkNotNull(specs[name]) { "Thiếu mảnh $name" }

    private fun keyOf(name: String, scale: Float) = "$name@${(scale * 1000).roundToInt()}"

    @Synchronized
    fun ready(name: String, scale: Float): Art? = cache[keyOf(name, scale)]

    // Giải nén và tính sẵn ở luồng nền, để đổi dáng hay mở Tổ không khựng.
    fun warm(name: String, scale: Float, rimPx: Float, done: (() -> Unit)? = null) {
        worker.execute {
            art(name, scale, rimPx)
            done?.invoke()
        }
    }

    // scale: điểm ảnh màn hình trên một đơn vị mảnh. rimPx: bề dày viền sáng trên màn.
    @Synchronized
    fun art(name: String, scale: Float, rimPx: Float): Art {
        val key = keyOf(name, scale)
        cache[key]?.let { return it }
        val spec = spec(name)
        // Hình gốc đủ nét cho cỡ lớn, không phóng quá một lần.
        val ratio = scale.coerceAtMost(1.4f)
        val body = shrink(decode("$name.webp"), (spec.width * ratio).roundToInt(), (spec.height * ratio).roundToInt())
        val real = body.width / spec.width.toFloat()
        val glow = if (name.startsWith("peek")) null else
            shrink(decode("$name-glow.webp"), (body.width / 2).coerceAtLeast(1), (body.height / 2).coerceAtLeast(1))
        val lids = spec.eyes.indices.map { decode("$name-lid$it.webp") }
        // Viền tính ở nửa độ phân giải: nhanh gấp bốn mà mắt không phân biệt được.
        val half = shrink(body, (body.width / 2).coerceAtLeast(1), (body.height / 2).coerceAtLeast(1))
        val rim = rim(half, (rimPx * real / scale / 2).coerceAtLeast(1f).roundToInt())
        val quarter = .22f
        val pad = 9
        val blur = blur(body, quarter, pad)
        val art = Art(spec, body, rim, blur, pad / (quarter * real), glow, lids, Rig(spec), real)
        cache[key] = art
        return art
    }

    @Synchronized
    fun clear() = cache.clear()

    fun close() = worker.shutdown()

    private fun decode(file: String): Bitmap {
        val bytes = read(file)
        val options = BitmapFactory.Options().apply { inScaled = false }
        return checkNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size, options)) { "Không đọc được $file" }
    }

    // Thu từng nửa rồi mới thu lẻ: thu một phát hơn hai lần sẽ răng cưa.
    private fun shrink(source: Bitmap, width: Int, height: Int): Bitmap {
        var bitmap = source
        while (bitmap.width >= width * 2 && bitmap.height >= height * 2) {
            bitmap = Bitmap.createScaledBitmap(bitmap, bitmap.width / 2, bitmap.height / 2, true)
        }
        return if (bitmap.width == width && bitmap.height == height) bitmap
        else Bitmap.createScaledBitmap(bitmap, maxOf(1, width), maxOf(1, height), true)
    }

    // Viền sáng: chỗ có thân mà dịch về phía nguồn sáng thì ra ngoài.
    private fun rim(body: Bitmap, reach: Int): Bitmap {
        val w = body.width
        val h = body.height
        val pixels = IntArray(w * h)
        body.getPixels(pixels, 0, w, 0, 0, w, h)
        val out = IntArray(w * h)
        val dx = -maxOf(1, (reach * .7f).roundToInt())
        for (y in 0 until h) for (x in 0 until w) {
            val a = pixels[y * w + x] ushr 24
            if (a == 0) continue
            var lit = 0
            for (step in 1..2) {
                val sx = x + dx * step / 2
                val sy = y - reach * step / 2
                // Ra ngoài mảnh thì lấy điểm ở rìa: cột bám mép không phải viền của con vật.
                val other = pixels[sy.coerceAtLeast(0) * w + sx.coerceIn(0, w - 1)] ushr 24
                lit += 255 - other
            }
            out[y * w + x] = a * lit / 510
        }
        // Làm nhoè nhẹ để viền tan vào thân, không thành đường kẻ kiểu hình dán.
        val soft = IntArray(w * h)
        for (y in 0 until h) for (x in 0 until w) {
            val i = y * w + x
            var sum = out[i] * 2
            sum += out[if (x > 0) i - 1 else i] + out[if (x < w - 1) i + 1 else i]
            sum += out[if (y > 0) i - w else i] + out[if (y < h - 1) i + w else i]
            soft[i] = (minOf(sum / 6, pixels[i] ushr 24) shl 24) or 0xFFFFFF
        }
        return Bitmap.createBitmap(soft, w, h, Bitmap.Config.ARGB_8888)
    }

    // Bóng mờ của dáng, dùng cho bóng đổ và quầng sáng. Ba lượt trung bình hộp.
    private fun blur(body: Bitmap, factor: Float, pad: Int): Bitmap {
        val w = ceil(body.width * factor).toInt()
        val h = ceil(body.height * factor).toInt()
        val small = shrink(body, w, h)
        val source = IntArray(w * h)
        small.getPixels(source, 0, w, 0, 0, w, h)
        val bw = w + pad * 2
        val bh = h + pad * 2
        var alpha = IntArray(bw * bh)
        for (y in 0 until h) for (x in 0 until w) alpha[(y + pad) * bw + x + pad] = source[y * w + x] ushr 24
        var other = IntArray(bw * bh)
        repeat(3) {
            box(alpha, other, bw, bh, 1, bw)
            box(other, alpha, bh, bw, bw, 1)
        }
        for (i in alpha.indices) other[i] = (alpha[i] shl 24) or 0xFFFFFF
        return Bitmap.createBitmap(other, bw, bh, Bitmap.Config.ARGB_8888)
    }

    private fun box(from: IntArray, to: IntArray, length: Int, lines: Int, step: Int, stride: Int) {
        val r = 2
        for (line in 0 until lines) {
            val start = line * stride
            var sum = 0
            for (i in -r..r) if (i in 0 until length) sum += from[start + i * step]
            for (i in 0 until length) {
                to[start + i * step] = sum / (2 * r + 1)
                if (i + r + 1 < length) sum += from[start + (i + r + 1) * step]
                if (i - r >= 0) sum -= from[start + (i - r) * step]
            }
        }
    }

    private fun parse(text: String): Map<String, SpriteSpec> {
        val root = JSONObject(text)
        val parts = mapOf("head" to Part.HEAD, "earL" to Part.EAR_L, "earR" to Part.EAR_R,
            "wingL" to Part.WING_L, "wingR" to Part.WING_R, "tail" to Part.TAIL, "chest" to Part.CHEST)
        fun JSONArray.f(i: Int) = getDouble(i).toFloat()
        fun JSONObject.f(key: String) = getDouble(key).toFloat()
        return root.keys().asSequence().associateWith { name ->
            val item = root.getJSONObject(name)
            val joints = item.getJSONArray("joints").let { list ->
                (0 until list.length()).map { i ->
                    val j = list.getJSONArray(i)
                    Joint(parts.getValue(j.getString(0)), j.f(1), j.f(2), j.f(3), j.f(4), j.f(5), j.f(6))
                }
            }
            val eyes = item.getJSONArray("eyes").let { list ->
                (0 until list.length()).map { i ->
                    val e = list.getJSONObject(i)
                    Eye(e.f("x"), e.f("y"), e.f("rx"), e.f("ry"), e.f("px"), e.f("py"), e.f("prx"), e.f("pry"),
                        e.f("prot"), e.f("lx"), e.f("ly"), e.f("ls"), Color.parseColor(e.getString("iris")))
                }
            }
            val anchor = item.getJSONArray("anchor")
            SpriteSpec(name, item.getInt("w"), item.getInt("h"), anchor.f(0), anchor.f(1),
                item.getInt("tall"), joints, eyes)
        }
    }
}
