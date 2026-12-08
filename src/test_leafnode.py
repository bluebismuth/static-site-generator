import unittest
from leafnode import LeafNode


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_to_html_multiple_props(self):
        node = LeafNode("a", "Docs", {"href": "https://boot.dev", "target": "_blank"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://boot.dev" target="_blank">Docs</a>',
        )

    def test_leaf_to_html_no_tag_returns_raw_text(self):
        node = LeafNode(None, "raw text")
        self.assertEqual(node.to_html(), "raw text")

    def test_leaf_to_html_no_value_raises(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_has_no_children(self):
        node = LeafNode("b", "bold")
        self.assertIsNone(node.children)

    def test_leaf_repr(self):
        node = LeafNode("p", "text", {"class": "lead"})
        self.assertEqual(repr(node), 'LeafNode(p, text, {\'class\': \'lead\'})')


if __name__ == "__main__":
    unittest.main()
