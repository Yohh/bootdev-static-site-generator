import os, shutil, sys

from helpers import markdown_to_html_node, extract_title

basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
print(f"Using basepath: {basepath}")


def copy_folder_to_another_folder(source: str, target: str) -> None:
    """
    Copy all files from source folder to target folder. If target folder does not exist, it will be created.
    If target folder exists, all files in it will be deleted before copying.
    1. Check if source folder exists and is a folder
    2. Check if target folder exists, if not create it
    3. If target folder exists, delete all files in it
    4. Copy all files from source to target
    5. Log the path being copied
    """
    if not os.path.exists(source):
        raise ValueError(f"Source folder '{source}' does not exist")
    if not os.path.isdir(source):
        raise ValueError(f"Source '{source}' is not a folder")
    if not os.path.exists(target):
        os.makedirs(target)
    if not os.path.isdir(target):
        raise ValueError(f"Target '{target}' is not a folder")
    # delete all files in target folder
    for filename in os.listdir(target):
        file_path = os.path.join(target, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception as e:
            print(f"Failed to delete {file_path}. Reason: {e}")
    # copy all files from source to target
    for item in os.listdir(source):
        # log the path being copied
        print(f"Copying {item} from {source} to {target}")
        s = os.path.join(source, item)
        d = os.path.join(target, item)
        if os.path.isdir(s):
            copy_folder_to_another_folder(s, d)
        else:
            shutil.copy(s, d)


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
    # replace any instance of href="/ with href="{basepath} to make links relative
    html_page = html_page.replace('href="/', f'href="{basepath}')
    # do the same for src="/"
    html_page = html_page.replace('src="/', f'src="{basepath}')
    print(f"Generated full HTML page:\n{html_page}")
    # if path does not exist, create it
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    # write html page to dest_path
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(html_page)
    print(f"Saved generated page to {dest_path}")


def generate_pages_recursive(
    dir_path_content: str, template_path: str, dest_dir_path: str
) -> None:
    """
    Recursively generate pages from content directory to destination directory using the given template.
    """
    for item in os.listdir(dir_path_content):
        s = os.path.join(dir_path_content, item)
        d = os.path.join(dest_dir_path, item)
        if os.path.isdir(s):
            if not os.path.exists(d):
                os.makedirs(d)
            generate_pages_recursive(s, template_path, d)
        else:
            if item.endswith(".md"):
                output_file = os.path.splitext(item)[0] + ".html"
                output_path = os.path.join(dest_dir_path, output_file)
                generate_page(s, template_path, output_path)
            else:
                shutil.copy(s, d)


def main():
    source = "./static"
    target = "./docs"
    copy_folder_to_another_folder(source, target)
    generate_pages_recursive("./content", "./template.html", "./docs")


main()
