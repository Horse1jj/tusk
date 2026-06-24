import pytest
from tusk.token import Token
from tusk.variable import Variable, istusk, is_ordinal_number, types_


class _FakeInterpreter:
    pass


def _tok(type_: str, value: str) -> Token:
    return Token(type_, value, _FakeInterpreter())


# ---------------------------------------------------------------------------
# istusk
# ---------------------------------------------------------------------------
class TestIstusk:
    def test_variable_is_tusk(self):
        v = Variable("x", 10)
        assert istusk(v) is True

    def test_plain_object_is_not_tusk(self):
        assert istusk(42) is False
        assert istusk("hello") is False
        assert istusk(None) is False

    def test_object_with_only_value(self):
        class OnlyValue:
            value = 1
        assert istusk(OnlyValue()) is False

    def test_object_with_both_attrs(self):
        class Both:
            value = 1
            properties = {}
        assert istusk(Both()) is True


# ---------------------------------------------------------------------------
# Variable
# ---------------------------------------------------------------------------
class TestVariable:
    def test_init_stores_name_and_value(self):
        v = Variable("count", 5)
        assert v.name == "count"
        assert v.value == 5
        assert v.properties == {}

    def test_get_value_returns_raw_value(self):
        v = Variable("x", "hello")
        assert v.get_value() == "hello"

    def test_get_value_unwraps_nested_variable(self):
        inner = Variable("inner", 99)
        outer = Variable("outer", inner)
        assert outer.get_value() == 99

    def test_update_property(self):
        v = Variable("obj", "base")
        v.update_property("color", "red")
        assert v.properties["color"] == "red"
        # after update_property, self.value is set to self
        assert v.value is v

    def test_repr_simple(self):
        v = Variable("n", 42)
        r = repr(v)
        assert "VARIABLE" in r
        assert "n" in r
        assert "42" in r

    def test_repr_self_referencing(self):
        v = Variable("obj", "x")
        v.update_property("a", 1)
        r = repr(v)
        assert "VARIABLE" in r
        assert "'a': 1" in r

    def test_properties_default_empty(self):
        v1 = Variable("a", 1)
        v2 = Variable("b", 2)
        assert v1.properties == {}
        assert v2.properties == {}


# ---------------------------------------------------------------------------
# types_ mapping
# ---------------------------------------------------------------------------
class TestTypesMapping:
    def test_number_maps_to_float(self):
        assert types_["NUMBER"] is float

    def test_string_maps_to_str(self):
        assert types_["STRING"] is str

    def test_bool_maps_to_bool(self):
        assert types_["BOOL"] is bool
        assert types_["BOOLEAN"] is bool

    def test_list_maps_to_list(self):
        assert types_["LIST"] is list

    def test_tson_maps_to_dict(self):
        assert types_["TSON"] is dict

    def test_nothing_maps_to_none(self):
        assert types_["NOTHING"] is None


# ---------------------------------------------------------------------------
# is_ordinal_number
# ---------------------------------------------------------------------------
class TestIsOrdinalNumber:
    @pytest.mark.parametrize("suffix,expected", [
        ("1st", 1),
        ("2nd", 2),
        ("3rd", 3),
        ("4th", 4),
        ("11th", 11),
        ("21st", 21),
        ("32nd", 32),
        ("100th", 100),
    ])
    def test_valid_ordinals(self, suffix, expected):
        t = _tok("IDENTIFIER", suffix)
        assert is_ordinal_number(t) == expected

    def test_non_identifier_returns_false(self):
        t = _tok("NUMBER", "1st")
        assert is_ordinal_number(t) is False

    def test_non_ordinal_identifier(self):
        t = _tok("IDENTIFIER", "hello")
        assert is_ordinal_number(t) is False

    def test_ordinal_suffix_but_non_numeric_prefix(self):
        t = _tok("IDENTIFIER", "abcst")
        assert is_ordinal_number(t) is False

    def test_just_suffix(self):
        t = _tok("IDENTIFIER", "st")
        assert is_ordinal_number(t) is False

    def test_case_insensitive(self):
        t = _tok("IDENTIFIER", "5TH")
        assert is_ordinal_number(t) == 5
