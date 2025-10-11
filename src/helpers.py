import re, os
from enum import Enum
from htmlnode import HtmlNode, LeafNode, ParentNode
from textnode import TextNode, TextType


def text_node_to_html_node(text_node: TextNode) -> HtmlNode:
    """
    Convert a TextNode to an HtmlNode.
    param text_node: TextNode
    return: HtmlNode
    """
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
        return LeafNode(
            "img", text_node.text, {"src": text_node.url, "alt": text_node.text}
        )
    else:
        raise ValueError(f"Unknown TextType: {text_node.text_type}")


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    """
    Split TextNodes in old_nodes by the given delimiter and wrap the delimited text in a new TextNode of the specified text_type.
    For example, splitting by "**" with text_type=TextType.BOLD will convert:
    [TextNode("Here is some **bold** text.", TextType.TEXT)]
    to:
    [TextNode("Here is some ", TextType.TEXT),
     TextNode("bold", TextType.BOLD),
     TextNode(" text.", TextType.TEXT)]
    If there are unmatched delimiters, a ValueError is raised.
    param old_nodes: list of TextNode
    param delimiter: str, the delimiter to split by (e.g., "`", "**", "_")
    param text_type: TextType, the type to assign to the delimited text
    return: list of TextNode
    """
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
            raise ValueError(
                f"Unmatched delimiter '{delimiter}' in text: {old_node.text}"
            )
        # Create new nodes alternating between TEXT and the specified text_type
        for i, part in enumerate(parts):
            if i % 2 == 0:
                if part:
                    new_nodes.append(TextNode(part, TextType.TEXT))
            else:
                new_nodes.append(TextNode(part, text_type))
    return new_nodes


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    """
    Extract markdown image syntax from text.
    Returns a list of tuples (alt_text, url).
    Example: "![alt text](image_url)" -> [("alt text", "image_url")]
    """
    pattern = r"!\[([^\]]*)\]\(([^)]+)\)"
    matches = re.findall(pattern, text)
    result = [(alt, url) for alt, url in matches]
    return result


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    """
    Extract markdown link syntax from text.
    Returns a list of tuples (link_text, url).
    Example: "[link text](url)" -> [("link text", "url")]
    """
    pattern = r"\[([^\]]+)\]\(([^)]+)\)"
    matches = re.findall(pattern, text)
    result = [(text, url) for text, url in matches]
    return result


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    """
    Split TextNodes in old_nodes by markdown image syntax and convert them to IMAGE TextNodes.
    For example, converting:
    [TextNode("Here is an image ![alt text](image_url) in the text.", TextType.TEXT)]
    to:
    [TextNode("Here is an image ", TextType.TEXT),
     TextNode("alt text", TextType.IMAGE, "image_url"),
     TextNode(" in the text.", TextType.TEXT)]
    If there are no images, the original nodes are returned.
    param old_nodes: list of TextNode
    return: list of TextNode
    """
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


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    """
    Split TextNodes in old_nodes by markdown link syntax and convert them to LINK TextNodes.
    For example, converting:
    [TextNode("Here is a link [link text](url) in the text.", TextType.TEXT)]
    to:
    [TextNode("Here is a link ", TextType.TEXT),
     TextNode("link text", TextType.LINK, "url"),
     TextNode(" in the text.", TextType.TEXT)]
    If there are no links, the original nodes are returned.
    param old_nodes: list of TextNode
    return: list of TextNode
    """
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


def text_to_textnodes(text: str) -> list[TextNode]:
    """
    Convert a plain text string to a list of TextNodes, handling markdown syntax for images, links, code, bold, and italic.
    The order of processing is important to correctly handle nested or overlapping markdown syntax.
    param text: str
    return: list of TextNode
    """
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    return nodes


def markdown_to_blocks(markdown: str) -> list[str]:
    """
    Split markdown text into blocks separated by one or more blank lines.
    Leading and trailing whitespace is stripped from each block.
    Empty blocks are ignored.
    param markdown: str
    return: list of str
    """
    raw_blocks = re.split(r"\n\s*\n", markdown.strip())
    blocks = [block.strip() for block in raw_blocks if block.strip()]
    return blocks


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def block_to_block_type(block: str) -> BlockType:
    """
    Determine the BlockType of a markdown block.
    param block: str
    return: BlockType
    """
    if block.startswith("#"):
        if re.match(r"^#{1,6}\s+", block):
            return BlockType.HEADING
        else:
            return BlockType.PARAGRAPH
    elif block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    elif block.startswith(">"):
        return BlockType.QUOTE
    # for unordered lists, match lines starting with -, *, or +
    elif re.match(r"^\s*[-*+]\s+", block):
        return BlockType.UNORDERED_LIST
    elif re.match(r"^\s*\d+\.\s+", block):
        return BlockType.ORDERED_LIST
    else:
        return BlockType.PARAGRAPH


def markdown_to_html_node(markdown: str) -> HtmlNode:
    """
    Convert markdown text to an HtmlNode tree.
    Supports paragraphs, headings, code blocks, blockquotes, unordered lists, and ordered lists.
    param markdown: str
    return: HtmlNode
    """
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
            block = block.replace("\n", " ")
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
            code_content = block[3:-3].strip("\n")
            if not code_content.endswith("\n"):
                code_content += "\n"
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


def extract_title(markdown) -> str:
    """
    Extract the title from markdown text.
    The title is defined as the first level 1 heading (# Heading).
    If the markdown does not starts with a level 1 heading, raise a ValueError.
    param markdown: str
    return: str
    """
    blocks = markdown_to_blocks(markdown)
    if not blocks:
        raise ValueError("Markdown is empty")
    first_block = blocks[0]
    if block_to_block_type(first_block) != BlockType.HEADING:
        raise ValueError("Markdown does not start with a heading")
    match = re.match(r"^#\s+(.*)", first_block)
    if not match:
        raise ValueError("First heading is not level 1")
    title = match.group(1).strip()
    print(f"Extracted title: {title}")
    return title


def generate_page(from_path: str, template_path: str, dest_path: str) -> None:
    """
    Generate an HTML page from a markdown file using a template.
    param from_path: str, path to the markdown file
    param template_path: str, path to the HTML template file
    param dest_path: str, path to save the generated HTML file
    """
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, "r", encoding="utf-8") as f:
        markdown = f.read()
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    # convert markdown to html node
    html_node = markdown_to_html_node(markdown)
    # convert html node to html string
    html_content = html_node.to_html()
    print(f"Generated HTML content:\n{html_content}")
    # extract title
    title = extract_title(markdown)
    print(f"Using title: {title}")
    # create full html page by replacing {{title}} and {{content}} in template
    html_page = template.replace("{{ Title }}", title).replace(
        "{{ Content }}", html_content
    )
    print(f"Generated full HTML page:\n{html_page}")
    # if path does not exist, create it
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    # write html page to dest_path
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(html_page)
    print(f"Saved generated page to {dest_path}")
