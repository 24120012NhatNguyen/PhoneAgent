package vn.rongmay.core.contract

internal typealias Obj = Map<String, Any>

@Suppress("UNCHECKED_CAST") // Chỉ bộ đọc bên dưới tạo Map, khóa luôn là chuỗi.
internal fun Any.asObject(): Obj = requireNotNull(this as? Obj)
internal fun Any.asString(): String = requireNotNull(this as? String)
internal fun Any.asInt(): Int {
    require(this is Long && this in Int.MIN_VALUE..Int.MAX_VALUE)
    return toInt()
}

// Tập con JSON của v1. Không ép kiểu, không có null hoặc số thực.
internal object Json {
    const val MAX_LENGTH = 16_384
    const val MAX_DEPTH = 16

    fun read(source: String): Obj {
        require(source.length <= MAX_LENGTH)
        return Parser(source).read()
    }

    private class Parser(private val source: String) {
        private var index = 0
        private fun peek(): Char = source.getOrNull(index) ?: '\u0000'
        private fun next(): Char {
            require(index < source.length)
            return source[index++]
        }
        private fun space() {
            while (peek() in " \n\r\t") index++
        }
        private fun accept(c: Char): Boolean {
            if (peek() != c) return false
            index++
            return true
        }

        fun read(): Obj {
            val result = value(0).asObject()
            space()
            require(index == source.length)
            return result
        }

        private fun value(depth: Int): Any {
            space()
            return when (peek()) {
                '{' -> {
                    val fields = linkedMapOf<String, Any>()
                    container(depth, '}') {
                        val key = string()
                        require(key !in fields)
                        space()
                        require(accept(':'))
                        fields[key] = value(depth + 1)
                    }
                    fields
                }
                '[' -> {
                    val values = mutableListOf<Any>()
                    container(depth, ']') { values.add(value(depth + 1)) }
                    values
                }
                '"' -> string()
                't' -> literal("true", true)
                'f' -> literal("false", false)
                '-', in '0'..'9' -> integer()
                else -> throw IllegalArgumentException("JSON sai ở vị trí $index")
            }
        }

        private fun container(depth: Int, end: Char, item: () -> Unit) {
            require(depth < MAX_DEPTH)
            index++
            space()
            if (accept(end)) return
            do {
                space()
                item()
                space()
            } while (accept(','))
            require(accept(end))
        }

        private fun literal(word: String, result: Boolean): Boolean {
            require(source.startsWith(word, index))
            index += word.length
            return result
        }

        private fun integer(): Long {
            val start = index
            accept('-')
            if (!accept('0')) {
                require(peek() in '1'..'9')
                while (peek() in '0'..'9') index++
            }
            return requireNotNull(source.substring(start, index).toLongOrNull())
        }

        private fun string(): String {
            require(accept('"'))
            val result = StringBuilder()
            while (!accept('"')) {
                val c = next()
                require(c >= ' ')
                if (c != '\\') result.append(c) else result.append(escape())
            }
            return result.toString().also { require(it.isWellFormed()) }
        }

        private fun escape(): Char = when (val c = next()) {
            '"', '/', '\\' -> c
            'b' -> '\b'
            'f' -> '\u000c'
            'n' -> '\n'
            'r' -> '\r'
            't' -> '\t'
            'u' -> {
                var code = 0
                repeat(4) {
                    val digit = next()
                    require(digit in "0123456789abcdefABCDEF")
                    code = code * 16 + digit.digitToInt(16)
                }
                code.toChar()
            }
            else -> throw IllegalArgumentException("Escape JSON sai")
        }
    }

    fun write(fields: Obj): String = buildString { appendValue(fields, 0) }

    private fun StringBuilder.appendValue(value: Any, depth: Int) {
        when (value) {
            is Map<*, *> -> {
                require(depth < MAX_DEPTH)
                append('{')
                value.entries.forEachIndexed { i, (key, item) ->
                    if (i > 0) append(',')
                    quoted(key as String)
                    append(':')
                    appendValue(requireNotNull(item), depth + 1)
                }
                append('}')
            }
            is List<*> -> {
                require(depth < MAX_DEPTH)
                append('[')
                value.forEachIndexed { i, item ->
                    if (i > 0) append(',')
                    appendValue(requireNotNull(item), depth + 1)
                }
                append(']')
            }
            is String -> quoted(value)
            is Int, is Long, is Boolean -> append(value)
            else -> error("Kiểu ngoài hợp đồng")
        }
        require(length <= MAX_LENGTH)
    }

    private fun StringBuilder.quoted(text: String) {
        require(text.length <= MAX_LENGTH && text.isWellFormed())
        append('"')
        for (c in text) when (c) {
            '"', '\\' -> append('\\').append(c)
            '\n' -> append("\\n")
            '\r' -> append("\\r")
            '\t' -> append("\\t")
            '\b' -> append("\\b")
            '\u000c' -> append("\\f")
            in '\u0000'..'\u001f' -> append("\\u").append(c.code.toString(16).padStart(4, '0'))
            else -> append(c)
        }
        append('"')
    }
}

internal fun String.isWellFormed(): Boolean = codePoints().noneMatch { it in 0xd800..0xdfff }
