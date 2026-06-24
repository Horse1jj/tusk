import pytest
from tusk.lexer import Lexer, KEYWORDS, EFFECTS, STRUCTURES, EVENT_TYPES, COLORS


class _FakeInterpreter:
    debug = False

    def debug_msg(self, *args, **kwargs):
        pass

    def error(self, *args, **kwargs):
        pass


def _lex(text: str):
    interp = _FakeInterpreter()
    lexer = Lexer(text, interp)
    return lexer.classify_tokens()


def _types(tokens):
    return [t.type for t in tokens]


def _values(tokens):
    return [t.value for t in tokens]


# ---------------------------------------------------------------------------
# Basic token classification
# ---------------------------------------------------------------------------
class TestBasicTokens:
    def test_number_token(self):
        tokens = _lex("42")
        assert tokens[0].type == "NUMBER"
        assert tokens[0].value == "42"

    def test_string_double_quotes(self):
        tokens = _lex('"hello"')
        assert tokens[0].type == "STRING"
        assert tokens[0].value == "hello"

    def test_string_single_quotes(self):
        tokens = _lex("'hello'")
        assert tokens[0].type == "STRING"
        assert tokens[0].value == "hello"

    def test_bool_true(self):
        tokens = _lex("true")
        assert tokens[0].type == "BOOL"
        assert tokens[0].value == "true"

    def test_bool_false(self):
        tokens = _lex("false")
        assert tokens[0].type == "BOOL"
        assert tokens[0].value == "false"

    def test_nothing(self):
        tokens = _lex("nothing")
        assert tokens[0].type == "NOTHING"
        assert tokens[0].value == "nothing"

    def test_identifier(self):
        tokens = _lex("myvar")
        assert tokens[0].type == "IDENTIFIER"
        assert tokens[0].value == "myvar"


# ---------------------------------------------------------------------------
# Keywords, effects, structures
# ---------------------------------------------------------------------------
class TestKeywordsEffectsStructures:
    @pytest.mark.parametrize("kw", ["to", "then", "else", "from", "of"])
    def test_keywords(self, kw):
        tokens = _lex(kw)
        assert tokens[0].type == "KEYWORD"
        assert tokens[0].value == kw

    @pytest.mark.parametrize("eff", ["set", "print", "wait", "add", "remove"])
    def test_effects(self, eff):
        tokens = _lex(eff)
        assert tokens[0].type == "EFFECT"
        assert tokens[0].value == eff

    @pytest.mark.parametrize("struct", ["if", "while", "function", "loop"])
    def test_structures(self, struct):
        tokens = _lex(struct)
        assert tokens[0].type == "STRUCTURE"
        assert tokens[0].value == struct

    @pytest.mark.parametrize("evt", ["voice", "join", "leave", "typing", "ready"])
    def test_event_types(self, evt):
        tokens = _lex(evt)
        assert tokens[0].type == "EVENT_TYPE"
        assert tokens[0].value == evt

    def test_message_and_reaction_are_keywords(self):
        """'message' and 'reaction' appear in both KEYWORDS and EVENT_TYPES;
        the lexer checks KEYWORDS first so they are classified as KEYWORD."""
        for word in ["message", "reaction"]:
            tokens = _lex(word)
            assert tokens[0].type == "KEYWORD"


# ---------------------------------------------------------------------------
# Operators, comparisons, logic
# ---------------------------------------------------------------------------
class TestOperatorsComparisonsLogic:
    @pytest.mark.parametrize("op", ["+", "-", "*", "/", "%"])
    def test_operators(self, op):
        tokens = _lex(f"1 {op} 2")
        types = _types(tokens)
        assert "OPERATOR" in types

    @pytest.mark.parametrize("cmp", ["<", ">", "<=", ">=", "==", "!=", "is"])
    def test_comparisons(self, cmp):
        tokens = _lex(f"x {cmp} y")
        types = _types(tokens)
        assert "COMPARISION" in types

    @pytest.mark.parametrize("logic", ["and", "or", "not", "contains", "in"])
    def test_logic(self, logic):
        tokens = _lex(f"x {logic} y")
        types = _types(tokens)
        assert "LOGIC" in types


# ---------------------------------------------------------------------------
# Punctuation
# ---------------------------------------------------------------------------
class TestPunctuation:
    def test_parentheses(self):
        tokens = _lex("(x)")
        types = _types(tokens)
        assert "LEFT_PAR" in types
        assert "RIGHT_PAR" in types

    def test_curly_braces(self):
        tokens = _lex("{x}")
        types = _types(tokens)
        assert "LEFT_CURLY" in types
        assert "RIGHT_CURLY" in types

    def test_square_brackets(self):
        tokens = _lex("[x]")
        types = _types(tokens)
        assert "LEFT_SQUARE" in types
        assert "RIGHT_SQUARE" in types

    def test_comma(self):
        tokens = _lex("a,b")
        types = _types(tokens)
        assert "COMMA" in types

    def test_colon(self):
        tokens = _lex("a:b")
        types = _types(tokens)
        assert "COLON" in types

    def test_semicolon(self):
        tokens = _lex("a;b")
        types = _types(tokens)
        assert "SEMICOLON" in types


# ---------------------------------------------------------------------------
# Strings & escaping
# ---------------------------------------------------------------------------
class TestStrings:
    def test_string_with_escape_newline(self):
        tokens = _lex('"hello\\nworld"')
        assert tokens[0].type == "STRING"
        assert tokens[0].value == "hello\nworld"

    def test_empty_string(self):
        tokens = _lex('""')
        assert tokens[0].type == "STRING"
        assert tokens[0].value == ""

    def test_string_with_numbers(self):
        tokens = _lex('"abc123"')
        assert tokens[0].type == "STRING"
        assert tokens[0].value == "abc123"


# ---------------------------------------------------------------------------
# Comments
# ---------------------------------------------------------------------------
class TestComments:
    def test_comment_skipped(self):
        tokens = _lex("# this is a comment\n42")
        types = _types(tokens)
        values = _values(tokens)
        assert "42" in values

    def test_inline_comment(self):
        tokens = _lex("42 # comment")
        assert tokens[0].type == "NUMBER"
        assert tokens[0].value == "42"


# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------
class TestColors:
    def test_named_color(self):
        tokens = _lex("red")
        assert tokens[0].type == "COLOR"
        assert tokens[0].value == "#ff0000"

    def test_hex_color_standalone_not_classified(self):
        """Standalone '#abcdef' — the '#' is consumed by the comment check
        but not appended to the current token, so the resulting token is
        the identifier 'abcdef' rather than a COLOR token."""
        tokens = _lex("#abcdef")
        # This is a known lexer limitation
        assert tokens[0].type == "IDENTIFIER"
        assert tokens[0].value == "abcdef"


# ---------------------------------------------------------------------------
# Time tokens
# ---------------------------------------------------------------------------
class TestTimeTokens:
    @pytest.mark.parametrize("unit", ["seconds", "minutes", "hours", "days"])
    def test_time_unit_plural(self, unit):
        tokens = _lex(unit)
        assert tokens[0].type == "TIME"
        # plural suffix stripped
        assert tokens[0].value == unit[:-1]

    def test_time_unit_singular(self):
        tokens = _lex("second")
        assert tokens[0].type == "TIME"
        assert tokens[0].value == "second"


# ---------------------------------------------------------------------------
# Special tokens
# ---------------------------------------------------------------------------
class TestSpecialTokens:
    def test_end_structure(self):
        tokens = _lex("end")
        assert tokens[0].type == "ENDSTRUCTURE"

    def test_break_structure_return(self):
        tokens = _lex("return")
        assert tokens[0].type == "BREAKSTRUCTURE"

    def test_break_structure_break(self):
        tokens = _lex("break")
        assert tokens[0].type == "BREAKSTRUCTURE"

    def test_endscript_appended(self):
        tokens = _lex("42")
        assert tokens[-1].type == "ENDSCRIPT"


# ---------------------------------------------------------------------------
# Type tokens
# ---------------------------------------------------------------------------
class TestTypeTokens:
    @pytest.mark.parametrize("t", ["NUMBER", "STRING", "BOOL", "BOOLEAN", "LIST", "NOTHING"])
    def test_type_token(self, t):
        tokens = _lex(t)
        assert tokens[0].type == "TYPE"
        assert tokens[0].value == t


# ---------------------------------------------------------------------------
# Multi-token sequences
# ---------------------------------------------------------------------------
class TestMultiToken:
    def test_set_variable(self):
        tokens = _lex('set x to 5')
        types = _types(tokens)
        assert types[0] == "EFFECT"      # set
        assert types[1] == "IDENTIFIER"  # x
        assert types[2] == "KEYWORD"     # to
        assert types[3] == "NUMBER"      # 5
        assert types[4] == "ENDSCRIPT"

    def test_print_string(self):
        tokens = _lex('print "hello"')
        types = _types(tokens)
        assert types[0] == "EFFECT"  # print
        assert types[1] == "STRING"  # hello

    def test_if_then_end(self):
        tokens = _lex("if true then end")
        types = _types(tokens)
        assert types[0] == "STRUCTURE"     # if
        assert types[1] == "BOOL"          # true
        assert types[2] == "KEYWORD"       # then
        assert types[3] == "ENDSTRUCTURE"  # end

    def test_arithmetic(self):
        tokens = _lex("1 + 2")
        types = _types(tokens)
        assert types == ["NUMBER", "OPERATOR", "NUMBER", "ENDSCRIPT"]

    def test_property_access(self):
        tokens = _lex("myvar's name")
        types = _types(tokens)
        assert "PROPERTY" in types
