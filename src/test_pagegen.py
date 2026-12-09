import os
import tempfile
import unittest

from pagegen import extract_title, generate_page, generate_pages_recursive

TEMPLATE = '<title>{{ Title }}</title><a href="/x.css"></a><body>{{ Content }}</body>'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as file:
        file.write(text)


def read(path):
    with open(path) as file:
        return file.read()


class TestExtractTitle(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(extract_title("# Hello"), "Hello")

    def test_strips_whitespace(self):
        self.assertEqual(extract_title("#   Hello world   "), "Hello world")

    def test_title_not_on_first_line(self):
        self.assertEqual(extract_title("intro\n\n# Real Title\n\nbody"), "Real Title")

    def test_ignores_lower_level_headings(self):
        self.assertEqual(extract_title("## Sub\n# Top"), "Top")

    def test_no_h1_raises(self):
        with self.assertRaises(ValueError):
            extract_title("## only a sub heading\n\ntext")

    def test_hash_without_space_is_not_a_title(self):
        with self.assertRaises(ValueError):
            extract_title("#nospace")


class TestGeneratePage(unittest.TestCase):
    def test_fills_template_and_creates_directories(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/in/page.md", "# My Title\n\nHello **there**")
            write(f"{root}/template.html", TEMPLATE)
            generate_page(f"{root}/in/page.md", f"{root}/template.html", f"{root}/out/deep/page.html")
            self.assertEqual(
                read(f"{root}/out/deep/page.html"),
                '<title>My Title</title><a href="/x.css"></a><body><div><h1>My Title</h1><p>Hello <b>there</b></p></div></body>',
            )

    def test_basepath_rewrites_href_and_src(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/page.md", "# T\n\n[go](/blog/a) ![pic](/images/p.png)")
            write(f"{root}/template.html", TEMPLATE)
            generate_page(f"{root}/page.md", f"{root}/template.html", f"{root}/out.html", "/repo/")
            html = read(f"{root}/out.html")
            self.assertIn('<a href="/repo/x.css">', html)
            self.assertIn('<a href="/repo/blog/a">go</a>', html)
            self.assertIn('<img src="/repo/images/p.png" alt="pic">', html)

    def test_external_links_are_not_rewritten(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/page.md", "# T\n\n[out](https://boot.dev)")
            write(f"{root}/template.html", TEMPLATE)
            generate_page(f"{root}/page.md", f"{root}/template.html", f"{root}/out.html", "/repo/")
            self.assertIn('<a href="https://boot.dev">out</a>', read(f"{root}/out.html"))


class TestGeneratePagesRecursive(unittest.TestCase):
    def test_mirrors_directory_structure(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/content/index.md", "# Home")
            write(f"{root}/content/blog/post/index.md", "# Post")
            write(f"{root}/content/contact/index.md", "# Contact")
            write(f"{root}/content/notes.txt", "not markdown")
            write(f"{root}/template.html", TEMPLATE)
            generate_pages_recursive(f"{root}/content", f"{root}/template.html", f"{root}/public")
            self.assertIn("<h1>Home</h1>", read(f"{root}/public/index.html"))
            self.assertIn("<h1>Post</h1>", read(f"{root}/public/blog/post/index.html"))
            self.assertIn("<h1>Contact</h1>", read(f"{root}/public/contact/index.html"))
            self.assertFalse(os.path.exists(f"{root}/public/notes.txt"))
            self.assertFalse(os.path.exists(f"{root}/public/notes.html"))

    def test_basepath_is_passed_down(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/content/a/b/index.md", "# Deep\n\n[home](/)")
            write(f"{root}/template.html", TEMPLATE)
            generate_pages_recursive(f"{root}/content", f"{root}/template.html", f"{root}/out", "/r/")
            self.assertIn('<a href="/r/">home</a>', read(f"{root}/out/a/b/index.html"))


if __name__ == "__main__":
    unittest.main()
