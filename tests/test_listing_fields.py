import unittest

from list_updater.formatter import create_md_table, get_link


class ListingFieldsTest(unittest.TestCase):
    def test_listing_text_and_links(self):
        row = dict(
            company_name="R&D [Lab](text)",
            company_url="https://example.org/?a=1",
            title='Engineer <Systems> "A"',
            locations=["A & B", "C < D"],
            terms=["Fall & Winter"],
            source="Community",
            active=True,
            date_posted=1,
            sponsorship="",
            url="https://example.org/job?q=1&lang=en#apply",
        )
        table = create_md_table([row], off_season=True)
        self.assertIn("R&amp;D [Lab](text)", table)
        self.assertIn("Engineer &lt;Systems&gt; &quot;A&quot;", table)
        self.assertIn("A &amp; B<br>C &lt; D", table)
        self.assertIn("Fall &amp; Winter", table)
        self.assertIn("?q=1&amp;lang=en&amp;utm_source=Simplify&amp;ref=Simplify#apply", table)
        self.assertIn(
            '<a href="https://example.org/?a=1&amp;utm_source=GHList&amp;utm_medium=company">R&amp;D [Lab](text)</a>',
            table,
        )
        self.assertEqual(table.count("<a href="), 2)

    def test_invalid_or_closed_link(self):
        for url in ["relative", "https://", "https://example.org/a b"]:
            self.assertNotIn("href", get_link(dict(active=True, url=url)))
        self.assertEqual(get_link(dict(active=False)), "🔒")
