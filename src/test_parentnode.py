import unittest
from leafnode import LeafNode
from parentnode import ParentNode


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_mixed_children(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>",
        )

    def test_to_html_with_props(self):
        node = ParentNode("a", [LeafNode(None, "link")], {"href": "https://boot.dev"})
        self.assertEqual(node.to_html(), '<a href="https://boot.dev">link</a>')

    def test_to_html_empty_children_list(self):
        node = ParentNode("div", [])
        self.assertEqual(node.to_html(), "<div></div>")

    def test_to_html_deep_nesting(self):
        node = ParentNode(
            "div",
            [ParentNode("section", [ParentNode("p", [LeafNode("i", "deep")])])],
        )
        self.assertEqual(
            node.to_html(),
            "<div><section><p><i>deep</i></p></section></div>",
        )

    def test_no_tag_raises(self):
        node = ParentNode(None, [LeafNode("b", "x")])
        with self.assertRaises(ValueError) as ctx:
            node.to_html()
        self.assertEqual(str(ctx.exception), "ParentNode must have a tag")

    def test_no_children_raises(self):
        node = ParentNode("div", None)
        with self.assertRaises(ValueError) as ctx:
            node.to_html()
        self.assertEqual(str(ctx.exception), "ParentNode must have children")

    def test_child_without_tag_renders_raw(self):
        node = ParentNode("p", [LeafNode(None, "raw")])
        self.assertEqual(node.to_html(), "<p>raw</p>")


if __name__ == "__main__":
    unittest.main()
