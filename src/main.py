import os, shutil

from helpers import generate_page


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

def generate_pages_recursive(dir_path_content: str, template_path: str, dest_dir_path: str) -> None:
    '''
    Recursively generate pages from content directory to destination directory using the given template.
    '''
    for item in os.listdir(dir_path_content):
        s = os.path.join(dir_path_content, item)
        d = os.path.join(dest_dir_path, item)
        if os.path.isdir(s):
            if not os.path.exists(d):
                os.makedirs(d)
            generate_pages_recursive(s, template_path, d)
        else:
            if item.endswith('.md'):
                output_file = os.path.splitext(item)[0] + '.html'
                output_path = os.path.join(dest_dir_path, output_file)
                generate_page(s, template_path, output_path)
            else:
                shutil.copy(s, d)



def main():
    source = "./static"
    target = "./public"
    copy_folder_to_another_folder(source, target)
    generate_pages_recursive("./content", "./template.html", "./public")


main()
