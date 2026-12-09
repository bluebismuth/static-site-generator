import unittest

from blockmarkdown import BlockType, block_to_block_type, markdown_to_blocks


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        self.assertEqual(
            markdown_to_blocks(md),
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_heading_paragraph_list(self):
        md = "# This is a heading\n\nA paragraph.\n\n- one\n- two\n- three"
        self.assertEqual(
            markdown_to_blocks(md),
            ["# This is a heading", "A paragraph.", "- one\n- two\n- three"],
        )

    def test_excess_blank_lines_make_no_empty_blocks(self):
        md = "\n\n\n\nfirst\n\n\n\n\nsecond\n\n\n"
        self.assertEqual(markdown_to_blocks(md), ["first", "second"])

    def test_whitespace_is_stripped(self):
        self.assertEqual(markdown_to_blocks("  padded  \n\n\t tabbed\t"), ["padded", "tabbed"])

    def test_empty_document(self):
        self.assertEqual(markdown_to_blocks(""), [])
        self.assertEqual(markdown_to_blocks("\n\n  \n\n"), [])


class TestBlockToBlockType(unittest.TestCase):
    def test_paragraph(self):
        self.assertEqual(block_to_block_type("just some words"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("two\nlines"), BlockType.PARAGRAPH)

    def test_headings_one_to_six(self):
        for level in range(1, 7):
            block = "#" * level + " Heading"
            self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_seven_hashes_is_paragraph(self):
        self.assertEqual(block_to_block_type("####### too deep"), BlockType.PARAGRAPH)

    def test_heading_needs_space(self):
        self.assertEqual(block_to_block_type("#nospace"), BlockType.PARAGRAPH)

    def test_code(self):
        self.assertEqual(block_to_block_type("```\ncode here\nmore\n```"), BlockType.CODE)

    def test_code_needs_closing_fence(self):
        self.assertEqual(block_to_block_type("```\nnever closed"), BlockType.PARAGRAPH)

    def test_code_needs_newline_after_opening_fence(self):
        self.assertEqual(block_to_block_type("```code```"), BlockType.PARAGRAPH)

    def test_quote(self):
        self.assertEqual(block_to_block_type("> one\n> two"), BlockType.QUOTE)

    def test_quote_space_is_optional(self):
        self.assertEqual(block_to_block_type(">one\n>two"), BlockType.QUOTE)

    def test_quote_needs_every_line(self):
        self.assertEqual(block_to_block_type("> one\ntwo"), BlockType.PARAGRAPH)

    def test_unordered_list(self):
        self.assertEqual(block_to_block_type("- a\n- b\n- c"), BlockType.UNORDERED_LIST)

    def test_unordered_list_needs_space(self):
        self.assertEqual(block_to_block_type("-a\n-b"), BlockType.PARAGRAPH)

    def test_unordered_list_needs_every_line(self):
        self.assertEqual(block_to_block_type("- a\nb"), BlockType.PARAGRAPH)

    def test_ordered_list(self):
        self.assertEqual(block_to_block_type("1. a\n2. b\n3. c"), BlockType.ORDERED_LIST)

    def test_ordered_list_must_start_at_one(self):
        self.assertEqual(block_to_block_type("2. a\n3. b"), BlockType.PARAGRAPH)

    def test_ordered_list_must_count_up_by_one(self):
        self.assertEqual(block_to_block_type("1. a\n3. b"), BlockType.PARAGRAPH)

    def test_ordered_list_past_nine(self):
        block = "\n".join(f"{n}. item" for n in range(1, 12))
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)


if __name__ == "__main__":
    unittest.main()
