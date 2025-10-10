class HtmlNode:
    def __init__(self, tag = None, value = None, children = None , props = None) -> None:
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self) -> str:
        '''
        Convert the node and its children to an HTML string.
        This method should be implemented by subclasses.
        '''
        raise NotImplementedError("Subclasses must implement to_html method")
    
    def props_to_html(self) -> str:
        '''
        Convert props dictionary to HTML attributes string.
        E.g., {'class': 'my-class', 'id': 'my-id'} -> ' class="my-class" id="my-id"'
        '''
        if not self.props:
            return ""
        props_str = " ".join(f'{key}="{value}"' for key, value in self.props.items())
        return " " + props_str

    def __repr__(self) -> str:
        return f"HtmlNode(tag={self.tag}, value={self.value}, children={self.children}, props={self.props})" 

class LeafNode(HtmlNode):
    def __init__(self, tag: str | None, value: str | None, props: dict[str, str] | None = None) -> None:
        super().__init__(tag, value, None, props)

    def to_html(self) -> str:
        '''
        Convert the leaf node to an HTML string.
        If tag is None, return just the value.
        E.g., <tag props>value</tag> or just value if tag is None.
        '''
        if self.value is None:
            raise ValueError("LeafNode must have a value")
        if self.tag is None:
            return self.value
        props_str = self.props_to_html()
        return f"<{self.tag}{props_str}>{self.value}</{self.tag}>"

class ParentNode(HtmlNode):
    def __init__(self, tag: str | None, children: list[HtmlNode], props: dict | None = None) -> None:
        super().__init__(tag, None, children, props)

    def to_html(self) -> str:
        '''
        Convert the parent node and its children to an HTML string.
        E.g., <tag props>children_html</tag>
        '''
        if self.tag is None:
            raise ValueError("ParentNode must have a tag")
        if not self.children:
            raise ValueError("ParentNode must have children")
        props_str = self.props_to_html()
        children_html = "".join(child.to_html() for child in self.children)
        return f"<{self.tag}{props_str}>{children_html}</{self.tag}>"
