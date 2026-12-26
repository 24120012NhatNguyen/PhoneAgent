package vn.rongmay.core.contract

import java.util.Collections
import java.util.Objects

public sealed interface Contract

public sealed interface VersionedContract : Contract {
    public val version: Int get() = 1
}

// Khoảng cách, ký tự định dạng và dấu tổ hợp không tự tạo thành nội dung.
// Cả ô Braille trống và các ký tự đệm Hangul cũng không hiện chữ.
private val visibleBase = Regex("""[^\p{Z}\p{Cf}\p{M}\u2800\u115F\u1160\u3164\uFFA0]""")

internal fun requireText(text: String) {
    require(text.length <= Json.MAX_LENGTH && text.isWellFormed())
    require(text.none { it.isISOControl() } && visibleBase.containsMatchIn(text))
}

private fun texts(values: List<String>): List<String> =
    Collections.unmodifiableList(values.toList().onEach(::requireText))

private val idSegment = Regex("[a-z][a-z0-9_]*")
private val fieldName = Regex("[a-z][a-zA-Z0-9_]*")
private val idWord = Regex("(?:^i|_i|I)[dD](?=$|[_A-Z0-9])")
private val reserved = setOf(
    "confirmed", "isconfirmed", "confirmation", "approved", "consent", "hasconsent",
    "confidence", "confidencescore", "score", "permission", "permissions", "authorized"
)

private fun requireFieldName(key: String) {
    require(fieldName.matches(key) && !idWord.containsMatchIn(key))
    require(key.replace("_", "").lowercase() !in reserved)
}

private fun schemaCopy(schema: Map<String, Parameter>): Map<String, Parameter> {
    val copy = schema.toMap()
    copy.keys.forEach(::requireFieldName)
    return Collections.unmodifiableMap(copy)
}

public enum class Risk { PLAY, TIMER, LOCAL_DATA, REMINDER, CONFIRM, CLOUD, DISABLED }

public data class Reactions(
    public val start: String,
    public val running: String,
    public val succeeded: String,
    public val failed: String,
    public val cancelled: String
) {
    init { listOf(start, running, succeeded, failed, cancelled).forEach(::requireText) }
}

public class SkillDefinition(
    public val id: String,
    schema: Map<String, Parameter>,
    permissions: List<String>,
    public val risk: Risk,
    public val visibility: String,
    public val unlock: String,
    examples: List<String>,
    counterExamples: List<String>,
    public val reactions: Reactions
) : VersionedContract {
    public val schema: Map<String, Parameter> = schemaCopy(schema)
    public val permissions: List<String> = texts(permissions)
    public val examples: List<String> = texts(examples)
    public val counterExamples: List<String> = texts(counterExamples)

    init {
        require('.' in id && id.splitToSequence('.').all(idSegment::matches))
        requireText(visibility)
        requireText(unlock)
        require(this.examples.isNotEmpty())
        require(this.permissions.distinct().size == this.permissions.size)
    }

    override fun equals(other: Any?): Boolean = other is SkillDefinition &&
        id == other.id && schema == other.schema && permissions == other.permissions &&
        risk == other.risk && visibility == other.visibility && unlock == other.unlock &&
        examples == other.examples && counterExamples == other.counterExamples && reactions == other.reactions

    override fun hashCode(): Int =
        Objects.hash(id, schema, permissions, risk, visibility, unlock, examples, counterExamples, reactions)
}

public sealed interface Argument {
    public data class Text(public val value: String) : Argument {
        init { requireText(value) }
    }
    public data class Integer(public val value: Int) : Argument
    public class Group(fields: Map<String, Argument>) : Argument {
        public val fields: Map<String, Argument> = Collections.unmodifiableMap(fields.toMap())
        override fun equals(other: Any?): Boolean = other is Group && fields == other.fields
        override fun hashCode(): Int = fields.hashCode()
    }
}

public sealed class Parameter {
    public abstract val optional: Boolean

    public data class Text(
        public val maxLength: Int,
        override val optional: Boolean = false
    ) : Parameter() {
        init { require(maxLength in 1..Json.MAX_LENGTH) }
    }
    public data class Literal(
        public val value: String,
        override val optional: Boolean = false
    ) : Parameter() {
        init { requireText(value) }
    }
    public class Choice(values: List<String>, override val optional: Boolean = false) : Parameter() {
        public val values: List<String> = texts(values)
        init { require(this.values.isNotEmpty() && this.values.distinct().size == this.values.size) }

        override fun equals(other: Any?): Boolean =
            other is Choice && optional == other.optional && values == other.values
        override fun hashCode(): Int = Objects.hash(values, optional)
    }
    public data class Integer(
        public val min: Int,
        public val max: Int,
        public val nonZero: Boolean = false,
        override val optional: Boolean = false
    ) : Parameter() {
        init { require(min <= max && !(nonZero && min == 0 && max == 0)) }
    }
    public class Group(
        fields: Map<String, Parameter>,
        override val optional: Boolean = false
    ) : Parameter() {
        public val fields: Map<String, Parameter> = schemaCopy(fields)
        override fun equals(other: Any?): Boolean =
            other is Group && optional == other.optional && fields == other.fields
        override fun hashCode(): Int = Objects.hash(fields, optional)
    }

    // Giá trị của trường tag chọn đúng một bộ tham số đi kèm.
    public class Variant(
        public val tag: String,
        cases: Map<String, Map<String, Parameter>>,
        override val optional: Boolean = false
    ) : Parameter() {
        public val cases: Map<String, Map<String, Parameter>> = Collections.unmodifiableMap(
            cases.mapValues { (value, fields) ->
                requireText(value)
                require(tag !in fields)
                schemaCopy(fields)
            }
        )
        init {
            requireFieldName(tag)
            require(this.cases.isNotEmpty())
        }

        override fun equals(other: Any?): Boolean =
            other is Variant && optional == other.optional && tag == other.tag && cases == other.cases
        override fun hashCode(): Int = Objects.hash(tag, cases, optional)
    }
}

private fun validate(schema: Map<String, Parameter>, args: Map<String, Argument>) {
    require(schema.keys.containsAll(args.keys))
    for ((name, rule) in schema) {
        if (rule.optional && name !in args) continue
        val arg = requireNotNull(args[name])
        when (rule) {
            is Parameter.Text -> require(arg is Argument.Text && arg.value.length <= rule.maxLength)
            is Parameter.Literal -> require(arg is Argument.Text && arg.value == rule.value)
            is Parameter.Choice -> require(arg is Argument.Text && arg.value in rule.values)
            is Parameter.Integer -> require(arg is Argument.Integer && arg.value in rule.min..rule.max &&
                (!rule.nonZero || arg.value != 0))
            is Parameter.Group -> {
                require(arg is Argument.Group)
                validate(rule.fields, arg.fields)
            }
            is Parameter.Variant -> {
                require(arg is Argument.Group)
                val tag = arg.fields[rule.tag]
                require(tag is Argument.Text)
                val fields = requireNotNull(rule.cases[tag.value])
                validate(fields, arg.fields - rule.tag)
            }
        }
    }
}

public sealed interface IntentProposal : Contract {
    public class Call(definition: SkillDefinition, args: Map<String, Argument>) : IntentProposal, VersionedContract {
        public val skill: String = definition.id
        public val args: Map<String, Argument> = Collections.unmodifiableMap(args.toMap())
        init {
            require(definition.risk != Risk.DISABLED)
            validate(definition.schema, this.args)
        }

        override fun equals(other: Any?): Boolean = other is Call && skill == other.skill && args == other.args
        override fun hashCode(): Int = Objects.hash(skill, args)
    }

    public data class Chat(public val text: String) : IntentProposal {
        init { requireText(text) }
    }
    public class Clarify(public val missing: String, choices: List<String>) : IntentProposal {
        public val choices: List<String> = texts(choices)
        init {
            requireText(missing)
            require(this.choices.size <= 3)
        }
        override fun equals(other: Any?): Boolean =
            other is Clarify && missing == other.missing && choices == other.choices
        override fun hashCode(): Int = Objects.hash(missing, choices)
    }
    public data class Unsupported(public val reason: String) : IntentProposal {
        init { requireText(reason) }
    }
}
