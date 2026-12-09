import unittest

from markdowntohtml import markdown_to_html_node


def render(md):
    return markdown_to_html_node(md).to_html()


class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        self.assertEqual(
            render(md),
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        self.assertEqual(
            render(md),
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_headings(self):
        md = "# One\n\n### Three with **bold**\n\n###### Six"
        self.assertEqual(
            render(md),
            "<div><h1>One</h1><h3>Three with <b>bold</b></h3><h6>Six</h6></div>",
        )

    def test_quote(self):
        md = "> a quote with _italic_\n> second line"
        self.assertEqual(
            render(md),
            "<div><blockquote>a quote with <i>italic</i>\nsecond line</blockquote></div>",
        )

    def test_unordered_list(self):
        md = "- one\n- **two**\n- [three](https://boot.dev)"
        self.assertEqual(
            render(md),
            '<div><ul><li>one</li><li><b>two</b></li><li><a href="https://boot.dev">three</a></li></ul></div>',
        )

    def test_ordered_list(self):
        md = "1. first\n2. second `x`\n3. third"
        self.assertEqual(
            render(md),
            "<div><ol><li>first</li><li>second <code>x</code></li><li>third</li></ol></div>",
        )

    def test_image_in_paragraph(self):
        md = "![alt text](/images/a.png)"
        self.assertEqual(
            render(md),
            '<div><p><img src="/images/a.png" alt="alt text"></img></p></div>',
        )

    def test_mixed_document_keeps_order(self):
        md = "# Title\n\nIntro text.\n\n- a\n- b\n\n1. x\n2. y\n\n> note"
        self.assertEqual(
            render(md),
            "<div><h1>Title</h1><p>Intro text.</p><ul><li>a</li><li>b</li></ul><ol><li>x</li><li>y</li></ol><blockquote>note</blockquote></div>",
        )

    def test_empty_document_is_empty_div(self):
        self.assertEqual(render(""), "<div></div>")


if __name__ == "__main__":
    unittest.main()
