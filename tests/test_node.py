import pytest
from tusk.node import Node


class TestNode:
    def test_1n_node(self):
        n = Node("1n", "test", ["val"])
        assert n.value == "val"
        assert n.left_node == "val"

    def test_invalid_type_raises(self):
        with pytest.raises(Exception, match="Node type not found"):
            Node("invalid", "test", [])
