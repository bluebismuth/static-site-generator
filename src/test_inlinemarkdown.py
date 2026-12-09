import unittest

from inlinemarkdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)
from textnode import TextNode, TextType


class TestExtractMarkdown(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_multiple_images(self):
        text = "![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        self.assertListEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            extract_markdown_images(text),
        )

    def test_extract_markdown_links(self):
        text = "A link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        self.assertListEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            extract_markdown_links(text),
        )

    def test_links_ignore_images(self):
        text = "![image](https://a.com/i.png) and [link](https://b.com)"
        self.assertListEqual([("link", "https://b.com")], extract_markdown_links(text))

    def test_images_ignore_links(self):
        text = "![image](https://a.com/i.png) and [link](https://b.com)"
        self.assertListEqual(
            [("image", "https://a.com/i.png")], extract_markdown_images(text)
        )

    def test_extract_nothing(self):
        self.assertListEqual([], extract_markdown_images("plain text"))
        self.assertListEqual([], extract_markdown_links("plain text"))


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
            split_nodes_delimiter([node], "`", TextType.CODE),
        )

    def test_bold(self):
        node = TextNode("This is text with a **bolded phrase** in the middle", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded phrase", TextType.BOLD),
                TextNode(" in the middle", TextType.TEXT),
            ],
            split_nodes_delimiter([node], "**", TextType.BOLD),
        )

    def test_italic(self):
        node = TextNode("an _italic_ word", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
            split_nodes_delimiter([node], "_", TextType.ITALIC),
        )

    def test_multiple_delimited_sections(self):
        node = TextNode("**a** and **b**", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("b", TextType.BOLD),
            ],
            split_nodes_delimiter([node], "**", TextType.BOLD),
        )

    def test_no_delimiter_keeps_text(self):
        node = TextNode("nothing special", TextType.TEXT)
        self.assertListEqual(
            [TextNode("nothing special", TextType.TEXT)],
            split_nodes_delimiter([node], "**", TextType.BOLD),
        )

    def test_non_text_nodes_pass_through(self):
        bold = TextNode("a **b** c", TextType.BOLD)
        self.assertListEqual(
            [bold], split_nodes_delimiter([bold], "**", TextType.BOLD)
        )

    def test_multiple_input_nodes(self):
        nodes = [
            TextNode("x `y`", TextType.TEXT),
            TextNode("already bold", TextType.BOLD),
            TextNode("`z` w", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("x ", TextType.TEXT),
                TextNode("y", TextType.CODE),
                TextNode("already bold", TextType.BOLD),
                TextNode("z", TextType.CODE),
                TextNode(" w", TextType.TEXT),
            ],
            split_nodes_delimiter(nodes, "`", TextType.CODE),
        )

    def test_unclosed_delimiter_raises(self):
        node = TextNode("This is **broken", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "**", TextType.BOLD)


class TestSplitNodesImageAndLink(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            split_nodes_image([node]),
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            split_nodes_link([node]),
        )

    def test_trailing_text_is_kept(self):
        node = TextNode("[a](https://a.com) tail", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.LINK, "https://a.com"),
                TextNode(" tail", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_no_empty_text_nodes(self):
        node = TextNode("![a](https://a.com/a.png)![b](https://a.com/b.png)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.IMAGE, "https://a.com/a.png"),
                TextNode("b", TextType.IMAGE, "https://a.com/b.png"),
            ],
            split_nodes_image([node]),
        )

    def test_no_match_returns_original(self):
        node = TextNode("plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_image([node]))
        self.assertListEqual([node], split_nodes_link([node]))

    def test_link_split_leaves_images_alone(self):
        node = TextNode("![img](https://a.com/i.png) and [link](https://b.com)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("![img](https://a.com/i.png) and ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://b.com"),
            ],
            split_nodes_link([node]),
        )

    def test_same_link_twice(self):
        node = TextNode("[a](https://a.com) and [a](https://a.com)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.LINK, "https://a.com"),
                TextNode(" and ", TextType.TEXT),
                TextNode("a", TextType.LINK, "https://a.com"),
            ],
            split_nodes_link([node]),
        )

    def test_non_text_nodes_pass_through(self):
        node = TextNode("[a](https://a.com)", TextType.BOLD)
        self.assertListEqual([node], split_nodes_link([node]))


class TestTextToTextNodes(unittest.TestCase):
    def test_full_example(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            text_to_textnodes(text),
        )

    def test_plain_text(self):
        self.assertListEqual(
            [TextNode("just words", TextType.TEXT)], text_to_textnodes("just words")
        )

    def test_code_contents_are_not_parsed(self):
        self.assertListEqual(
            [
                TextNode("run ", TextType.TEXT),
                TextNode("**not bold** _x_", TextType.CODE),
            ],
            text_to_textnodes("run `**not bold** _x_`"),
        )

    def test_underscore_in_url_is_not_italic(self):
        self.assertListEqual(
            [TextNode("file", TextType.LINK, "https://a.com/my_file_name")],
            text_to_textnodes("[file](https://a.com/my_file_name)"),
        )

    def test_unclosed_delimiter_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("an _unfinished word")

    def test_nodes_convert_to_html(self):
        from parentnode import ParentNode
        from textnode import text_node_to_html_node

        nodes = text_to_textnodes("Visit [Boot.dev](https://www.boot.dev) for **fun**")
        html = ParentNode("p", [text_node_to_html_node(n) for n in nodes]).to_html()
        self.assertEqual(
            html, '<p>Visit <a href="https://www.boot.dev">Boot.dev</a> for <b>fun</b></p>'
        )


if __name__ == "__main__":
    unittest.main()
