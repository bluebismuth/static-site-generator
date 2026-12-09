from blockmarkdown import BlockType, block_to_block_type, markdown_to_blocks
from inlinemarkdown import text_to_textnodes
from parentnode import ParentNode
from textnode import TextNode, TextType, text_node_to_html_node


def text_to_children(text):
    return [text_node_to_html_node(node) for node in text_to_textnodes(text)]


def paragraph_to_html_node(block):
    text = " ".join(block.split("\n"))
    return ParentNode("p", text_to_children(text))


def heading_to_html_node(block):
    level = len(block) - len(block.lstrip("#"))
    return ParentNode(f"h{level}", text_to_children(block[level + 1 :]))


def code_to_html_node(block):
    # Drop the opening "```\n" and the closing "```". Code is never parsed as Markdown.
    code = text_node_to_html_node(TextNode(block[4:-3], TextType.CODE))
    return ParentNode("pre", [code])


def quote_to_html_node(block):
    lines = [line[1:].lstrip() for line in block.split("\n")]
    return ParentNode("blockquote", text_to_children("\n".join(lines)))


def unordered_list_to_html_node(block):
    items = [ParentNode("li", text_to_children(line[2:])) for line in block.split("\n")]
    return ParentNode("ul", items)


def ordered_list_to_html_node(block):
    items = [
        ParentNode("li", text_to_children(line.split(". ", 1)[1]))
        for line in block.split("\n")
    ]
    return ParentNode("ol", items)


BLOCK_CONVERTERS = {
    BlockType.PARAGRAPH: paragraph_to_html_node,
    BlockType.HEADING: heading_to_html_node,
    BlockType.CODE: code_to_html_node,
    BlockType.QUOTE: quote_to_html_node,
    BlockType.UNORDERED_LIST: unordered_list_to_html_node,
    BlockType.ORDERED_LIST: ordered_list_to_html_node,
}


def markdown_to_html_node(markdown):
    children = []
    for block in markdown_to_blocks(markdown):
        convert = BLOCK_CONVERTERS[block_to_block_type(block)]
        children.append(convert(block))
    return ParentNode("div", children)
