package vn.rongmay.app

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioTrack
import android.util.Log
import java.util.Random
import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.pow
import kotlin.math.sin

// Tiếng nó kêu, tự tổng hợp nên không tốn dung lượng. Chỉ kêu khi được chạm,
// im khi máy để rung hay im lặng, và không chen vào lúc đang nghe nhạc.
internal class Chirp(context: Context) {
    private val audio = context.getSystemService(AudioManager::class.java)
    private var track: AudioTrack? = null

    fun play(touch: Touch) {
        if (audio.ringerMode != AudioManager.RINGER_MODE_NORMAL || audio.isMusicActive) return
        val samples = sound(touch)
        stop()
        try {
            val next = AudioTrack.Builder()
                .setAudioAttributes(AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build())
                .setAudioFormat(AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .setSampleRate(RATE).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                .setTransferMode(AudioTrack.MODE_STATIC)
                .setBufferSizeInBytes(samples.size * 2)
                .build()
            next.write(samples, 0, samples.size)
            next.setVolume(.5f)
            next.play()
            track = next
        } catch (e: UnsupportedOperationException) {
            Log.w("Chirp", "Máy không phát được tiếng", e)
        } catch (e: IllegalStateException) {
            Log.w("Chirp", "Máy không phát được tiếng", e)
        }
    }

    fun stop() {
        track?.release()
        track = null
    }

    // Một nốt trượt cao độ, có rung giọng và bao âm mềm, cộng vào đệm.
    private fun note(out: FloatArray, at: Float, length: Float, from: Float, to: Float, level: Float, trill: Float = 0f) {
        val start = (at * RATE).toInt()
        val count = (length * RATE).toInt()
        var phase = 0.0
        for (i in 0 until count) {
            if (start + i >= out.size) return
            val t = i / count.toFloat()
            val pitch = from * (to / from).pow(t) * (1 + .03f * sin(2 * PI.toFloat() * 28f * i / RATE))
            phase += 2 * PI * pitch / RATE
            val rise = (t / .12f).coerceAtMost(1f)
            val envelope = rise * exp(-t * 2.2f) * (1 - t)
            // Rung họng: biên độ dập dềnh như mèo kêu gừ.
            val purr = 1 - trill * (.5f + .5f * sin(2 * PI.toFloat() * 26f * i / RATE))
            val tone = sin(phase) + .28 * sin(2 * phase) + .1 * sin(3 * phase)
            out[start + i] += (tone * envelope * purr * level).toFloat()
        }
    }

    private fun sound(touch: Touch): ShortArray {
        val length = if (touch == Touch.CHIN) 1.0f else .5f
        val out = FloatArray((length * RATE).toInt())
        when (touch) {
            Touch.HEAD -> { note(out, 0f, .16f, 520f, 780f, .5f, .5f); note(out, .15f, .26f, 760f, 990f, .45f, .25f) }
            Touch.CHIN -> { note(out, 0f, .5f, 190f, 170f, .6f, .95f); note(out, .42f, .55f, 180f, 210f, .55f, .95f) }
            Touch.BELLY -> for (i in 0..2) note(out, i * .11f, .12f, 700f + i * 120f, 1050f + i * 120f, .4f)
            Touch.TAIL -> { note(out, 0f, .09f, 900f, 1350f, .55f); note(out, .12f, .22f, 820f, 430f, .42f, .4f) }
            Touch.WING -> {
                val random = Random(7)
                var low = 0f
                for (i in out.indices) {
                    val t = i / out.size.toFloat()
                    low += (random.nextFloat() * 2 - 1 - low) * .08f
                    val flap = .5f - .5f * sin(2 * PI.toFloat() * (t * 3.4f + .25f))
                    out[i] = low * flap * (1 - t) * .9f
                }
                note(out, .02f, .2f, 640f, 880f, .25f)
            }
        }
        return ShortArray(out.size) { (out[it].coerceIn(-1f, 1f) * 14000).toInt().toShort() }
    }

    private companion object { const val RATE = 22050 }
}
