import sys

from copystatic import copy_directory
from pagegen import generate_pages_recursive

STATIC_DIR = "static"
CONTENT_DIR = "content"
TEMPLATE_PATH = "template.html"
OUTPUT_DIR = "docs"


def main():
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    copy_directory(STATIC_DIR, OUTPUT_DIR)
    generate_pages_recursive(CONTENT_DIR, TEMPLATE_PATH, OUTPUT_DIR, basepath)


main()
