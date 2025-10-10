import re
from enum import Enum
from htmlnode import HtmlNode, LeafNode, ParentNode
from textnode import TextNode, TextType

def text_node_to_html_node(text_node) -> HtmlNode:
    if text_node.text_type == TextType.TEXT:
        return LeafNode(None, text_node.text)
    elif text_node.text_type == TextType.BOLD:
        return LeafNode("b", text_node.text)
    elif text_node.text_type == TextType.ITALIC:
        return LeafNode("i", text_node.text)
    elif text_node.text_type == TextType.CODE:
        return LeafNode("code", text_node.text)
    elif text_node.text_type == TextType.LINK:
        if not text_node.url:
            raise ValueError("Link TextNode must have a URL")
        return LeafNode("a", text_node.text, {"href": text_node.url})
    elif text_node.text_type == TextType.IMAGE:
        if not text_node.url:
            raise ValueError("Image TextNode must have a URL")
        return LeafNode("img", None, {"src": text_node.url, "alt": text_node.text})
    else:
        raise ValueError(f"Unknown TextType: {text_node.text_type}")

def split_nodes_delimiter(old_nodes, delimiter, text_type) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        # Only process TEXT nodes
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        parts = old_node.text.split(delimiter)
        if len(parts) == 1:
            new_nodes.append(old_node)
            continue
        # There should be an odd number of parts (text, delimiter, text, ...)
        if len(parts) % 2 == 0:
            raise ValueError(f"Unmatched delimiter '{delimiter}' in text: {old_node.text}")
        # Create new nodes alternating between TEXT and the specified text_type
        for i, part in enumerate(parts):
            if i % 2 == 0:
                if part:
                    new_nodes.append(TextNode(part, TextType.TEXT))
            else:
                new_nodes.append(TextNode(part, text_type))
    return new_nodes

def extract_markdown_images(text) -> list[tuple[str, str]]:
    pattern = r"!\[([^\]]*)\]\(([^)]+)\)"
    matches = re.findall(pattern, text)
    result = [(alt, url) for alt, url in matches]
    return result

def extract_markdown_links(text) -> list[tuple[str, str]]:
    pattern = r"\[([^\]]+)\]\(([^)]+)\)"
    matches = re.findall(pattern, text)
    result = [(text, url) for text, url in matches]
    return result

def split_nodes_image(old_nodes) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        # Only process TEXT nodes
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        parts = extract_markdown_images(old_node.text)
        if not parts:
            new_nodes.append(old_node)
            continue
        last_index = 0
        # Iterate through all matches and split the text accordingly
        for alt, url in parts:
            # Find the start index of the current match
            start_index = old_node.text.index(f"![{alt}]({url})", last_index)
            # Add the text before the match as a TEXT node
            if start_index > last_index:
                text_part = old_node.text[last_index:start_index]
                new_nodes.append(TextNode(text_part, TextType.TEXT))
            # Add the IMAGE node
            new_nodes.append(TextNode(alt, TextType.IMAGE, url))
            # Update last_index to the end of the current match for the next iteration
            last_index = start_index + len(f"![{alt}]({url})")
        # Add any remaining text after the last match as a TEXT node
        if last_index < len(old_node.text):
            text_part = old_node.text[last_index:]
            new_nodes.append(TextNode(text_part, TextType.TEXT))
    return new_nodes

def split_nodes_link(old_nodes) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        parts = extract_markdown_links(old_node.text)
        if not parts:
            new_nodes.append(old_node)
            continue
        last_index = 0
        for text, url in parts:
            start_index = old_node.text.index(f"[{text}]({url})", last_index)
            if start_index > last_index:
                text_part = old_node.text[last_index:start_index]
                new_nodes.append(TextNode(text_part, TextType.TEXT))
            new_nodes.append(TextNode(text, TextType.LINK, url))
            last_index = start_index + len(f"[{text}]({url})")
        if last_index < len(old_node.text):
            text_part = old_node.text[last_index:]
            new_nodes.append(TextNode(text_part, TextType.TEXT))
    return new_nodes

def text_to_textnodes(text) -> list[TextNode]:
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    return nodes

def markdown_to_blocks(markdown) -> list[str]:
    raw_blocks = re.split(r'\n\s*\n', markdown.strip())
    blocks = [block.strip() for block in raw_blocks if block.strip()]
    return blocks

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def block_to_block_type(block) -> BlockType:
    if block.startswith("#"):
        if re.match(r"^#{1,6}\s+", block):
            return BlockType.HEADING
        else:
            return BlockType.PARAGRAPH
    elif block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    elif block.startswith(">"):
        return BlockType.QUOTE
    elif re.match(r"^\s*[-*+]\s+", block):
        return BlockType.UNORDERED_LIST
    elif re.match(r"^\s*\d+\.\s+", block):
        return BlockType.ORDERED_LIST
    else:
        return BlockType.PARAGRAPH

def markdown_to_html_node(markdown) -> HtmlNode:
    # split markdown into blocks
    blocks = markdown_to_blocks(markdown)
    # loop over each block
    html_nodes = []
    for block in blocks:
        # determine block type
        block_type = block_to_block_type(block)
        # convert block to html node(s)
        if block_type == BlockType.PARAGRAPH:
            # paragraphs can have multiple lines, join them with \n
            block = block.replace('\n', ' ')
            text_nodes = text_to_textnodes(block)
            html_children = [text_node_to_html_node(tn) for tn in text_nodes]
            paragraph_node = ParentNode("p", html_children)
            html_nodes.append(paragraph_node)
        elif block_type == BlockType.HEADING:
            match = re.match(r"^(#{1,6})\s+(.*)", block)
            if match:
                hashes, content = match.groups()
                level = len(hashes)
                text_nodes = text_to_textnodes(content)
                html_children = [text_node_to_html_node(tn) for tn in text_nodes]
                heading_node = ParentNode(f"h{level}", html_children)
                html_nodes.append(heading_node)
        elif block_type == BlockType.CODE:
            code_content = block[3:-3].strip('\n')
            # add a \n at the end of code block if not present
            if not code_content.endswith('\n'):
                code_content += '\n'
            code_node = LeafNode("code", code_content)
            pre_node = ParentNode("pre", [code_node])
            html_nodes.append(pre_node)
        elif block_type == BlockType.QUOTE:
            quote_content = re.sub(r"^>\s?", "", block, flags=re.MULTILINE)
            text_nodes = text_to_textnodes(quote_content)
            html_children = [text_node_to_html_node(tn) for tn in text_nodes]
            quote_node = ParentNode("blockquote", html_children)
            html_nodes.append(quote_node)
        elif block_type == BlockType.UNORDERED_LIST:
            list_items = re.findall(r"^\s*[-*+]\s+(.*)", block, flags=re.MULTILINE)
            li_nodes = []
            for item in list_items:
                text_nodes = text_to_textnodes(item)
                html_children = [text_node_to_html_node(tn) for tn in text_nodes]
                li_node = ParentNode("li", html_children)
                li_nodes.append(li_node)
            ul_node = ParentNode("ul", li_nodes)
            html_nodes.append(ul_node)
        elif block_type == BlockType.ORDERED_LIST:
            list_items = re.findall(r"^\s*\d+\.\s+(.*)", block, flags=re.MULTILINE)
            li_nodes = []
            for item in list_items:
                text_nodes = text_to_textnodes(item)
                html_children = [text_node_to_html_node(tn) for tn in text_nodes]
                li_node = ParentNode("li", html_children)
                li_nodes.append(li_node)
            ol_node = ParentNode("ol", li_nodes)
            html_nodes.append(ol_node)
    # wrap all blocks in a div
    return ParentNode("div", html_nodes)


