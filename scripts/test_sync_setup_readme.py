import unittest

from sync_setup_readme import END_MARKER, START_MARKER, convert_page_links, update_readme


class SyncSetupReadmeTests(unittest.TestCase):
    def test_replaces_only_the_marked_block(self):
        source = f"# Page\n{START_MARKER}\nnew\n{END_MARKER}\n"
        readme = f"before\n{START_MARKER}\nold\n{END_MARKER}\nafter\n"
        self.assertEqual(
            update_readme(source, readme, "source", "readme", "client"),
            f"before\n{START_MARKER}\nnew\n{END_MARKER}\nafter\n",
        )

    def test_missing_markers_are_an_error(self):
        source = f"{START_MARKER}\nnew\n{END_MARKER}\n"
        with self.assertRaises(ValueError):
            update_readme(source, "no markers", "source", "readme", "client")

    def test_converts_image_sources(self):
        source = f'{START_MARKER}\n<img src="../assets/client/sicf.png">\n{END_MARKER}'
        readme = f"{START_MARKER}\n{END_MARKER}"
        self.assertIn(
            'src="https://raw.githubusercontent.com/RegestaItalia/trm-docs/main/docs/assets/client/sicf.png"',
            update_readme(source, readme, "source", "readme", "client"),
        )

    def test_converts_links_to_documentation_pages(self):
        for link, expected in {
            "btp_destination.md": "https://docs.trmregistry.com/client/btp_destination/",
            "../server/setup.md": "https://docs.trmregistry.com/server/setup/",
            "../server/setup.md#authorize-users": "https://docs.trmregistry.com/server/setup/#authorize-users",
            "../registry/index.md": "https://docs.trmregistry.com/registry/",
            "../index.md": "https://docs.trmregistry.com/",
        }.items():
            with self.subTest(link=link):
                self.assertEqual(convert_page_links(f"[text]({link})", "client"), f"[text]({expected})")

    def test_keeps_other_links(self):
        for link in ("#install-with-abapgit", "https://example.com/README.md"):
            with self.subTest(link=link):
                self.assertEqual(convert_page_links(f"[text]({link})", "client"), f"[text]({link})")


if __name__ == "__main__":
    unittest.main()
