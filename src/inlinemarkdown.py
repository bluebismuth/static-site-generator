import re

from textnode import TextNode, TextType

IMAGE_PATTERN = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
LINK_PATTERN = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"


def extract_markdown_images(text):
    return re.findall(IMAGE_PATTERN, text)


def extract_markdown_links(text):
    return re.findall(LINK_PATTERN, text)


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        parts = old_node.text.split(delimiter)
        if len(parts) % 2 == 0:
            raise ValueError(
                f"Invalid Markdown: no closing delimiter {delimiter!r} in: {old_node.text!r}"
            )
        for index, part in enumerate(parts):
            if part == "":
                continue
            # Even positions are outside the delimiters, odd positions are inside.
            kind = TextType.TEXT if index % 2 == 0 else text_type
            new_nodes.append(TextNode(part, kind))
    return new_nodes


def _split_nodes_by_match(old_nodes, extract, markdown_for, text_type):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        remaining = old_node.text
        for text, url in extract(remaining):
            before, remaining = remaining.split(markdown_for(text, url), 1)
            if before != "":
                new_nodes.append(TextNode(before, TextType.TEXT))
            new_nodes.append(TextNode(text, text_type, url))
        if remaining != "":
            new_nodes.append(TextNode(remaining, TextType.TEXT))
    return new_nodes


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_nodes_by_match(
        old_nodes,
        extract_markdown_images,
        lambda alt, url: f"![{alt}]({url})",
        TextType.IMAGE,
    )


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_nodes_by_match(
        old_nodes,
        extract_markdown_links,
        lambda text, url: f"[{text}]({url})",
        TextType.LINK,
    )


def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    # Order matters: each step only touches nodes that are still plain TEXT.
    # Code first, so its contents are never read as Markdown.
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    # Images and links before bold/italic, so "_" inside a URL is left alone.
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    return nodes
