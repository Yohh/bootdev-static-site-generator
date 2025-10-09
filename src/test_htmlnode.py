import unittest
   
from htmlnode import HtmlNode, LeafNode, ParentNode


class TestHtmlNode(unittest.TestCase):
    def test_init(self) -> None:
        node = HtmlNode("div", "Hello, World!", [], {"class": "container"})
        self.assertEqual(node.tag, "div")
        self.assertEqual(node.value, "Hello, World!")
        self.assertEqual(node.children, [])
        self.assertEqual(node.props, {"class": "container"})

    def test_repr(self) -> None:
        node = HtmlNode("span", "Sample Text", None, {"id": "sample"})
        expected_repr = "HtmlNode(tag=span, value=Sample Text, children=None, props={'id': 'sample'})"
        self.assertEqual(repr(node), expected_repr)

    def test_props_to_html_with_props(self) -> None:
        node = HtmlNode("a", "Link", None, {"href": "http://example.com", "target": "_blank"})
        expected_props_html = ' href="http://example.com" target="_blank"'
        self.assertEqual(node.props_to_html(), expected_props_html)

    def test_props_to_html_without_props(self) -> None:
        node = HtmlNode("p", "Paragraph")
        self.assertEqual(node.props_to_html(), "")

    def test_to_html_not_implemented(self) -> None:
        node = HtmlNode("div")
        with self.assertRaises(NotImplementedError):
            node.to_html()

class TestLeafNode(unittest.TestCase):
    def test_leafnode_init(self) -> None:
        leaf = LeafNode("p", "This is a paragraph.", {"class": "text"})
        self.assertEqual(leaf.tag, "p")
        self.assertEqual(leaf.value, "This is a paragraph.")
        self.assertIsNone(leaf.children)
        self.assertEqual(leaf.props, {"class": "text"})

    def test_leafnode_to_html_with_tag_and_props(self) -> None:
        leaf = LeafNode("a", "Click here", {"href": "http://example.com"})
        expected_html = '<a href="http://example.com">Click here</a>'
        self.assertEqual(leaf.to_html(), expected_html)

    def test_leafnode_to_html_with_tag_no_props(self) -> None:
        leaf = LeafNode("span", "Sample Text")
        expected_html = '<span>Sample Text</span>'
        self.assertEqual(leaf.to_html(), expected_html)

    def test_leafnode_to_html_no_tag(self) -> None:
        leaf = LeafNode(None, "Just text")
        expected_html = 'Just text'
        self.assertEqual(leaf.to_html(), expected_html)

class TestParentNode(unittest.TestCase):
    def test_parentnode_init(self) -> None:
        child1 = LeafNode("li", "Item 1")
        child2 = LeafNode("li", "Item 2")
        parent = ParentNode("ul", [child1, child2], {"class": "list"})
        self.assertEqual(parent.tag, "ul")
        self.assertIsNone(parent.value)
        self.assertEqual(parent.children, [child1, child2])
        self.assertEqual(parent.props, {"class": "list"})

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

    def test_to_html_no_tag(self) -> None:
        child_node = LeafNode("span", "child")
        parent_node = ParentNode(None, [child_node])
        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_to_html_no_children(self) -> None:
        parent_node = ParentNode("div", [])
        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_to_html_with_props(self) -> None:
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node], {"class": "container"})
        self.assertEqual(
            parent_node.to_html(),
            '<div class="container"><span>child</span></div>',
        )

    def test_to_html_without_props(self) -> None:
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span>child</span></div>",
        )

   
if __name__ == "__main__":
    unittest.main()
