import os

from markdowntohtml import markdown_to_html_node


def extract_title(markdown):
    for line in markdown.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError("Markdown has no h1 title (a line starting with '# ')")


def generate_page(from_path, template_path, dest_path, basepath="/"):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path) as file:
        markdown = file.read()
    with open(template_path) as file:
        template = file.read()

    content = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)

    page = template.replace("{{ Title }}", title).replace("{{ Content }}", content)
    page = page.replace('href="/', f'href="{basepath}')
    page = page.replace('src="/', f'src="{basepath}')

    directory = os.path.dirname(dest_path)
    if directory != "":
        os.makedirs(directory, exist_ok=True)
    with open(dest_path, "w") as file:
        file.write(page)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath="/"):
    for name in os.listdir(dir_path_content):
        from_path = os.path.join(dir_path_content, name)
        if os.path.isfile(from_path):
            if name.endswith(".md"):
                dest_path = os.path.join(dest_dir_path, name[:-3] + ".html")
                generate_page(from_path, template_path, dest_path, basepath)
        else:
            generate_pages_recursive(
                from_path, template_path, os.path.join(dest_dir_path, name), basepath
            )
