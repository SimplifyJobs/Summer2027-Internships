import unittest

from list_updater.category import create_category_table


def role(title, terms, date=1, active=True):
    return dict(
        title=title,
        terms=terms,
        category="Hardware Engineering",
        active=active,
        company_name="Example",
        locations=["Seattle, WA"],
        date_posted=date,
        source="Community",
        sponsorship="",
        url="https://example.org",
    )


class OffSeasonTest(unittest.TestCase):
    def test_each_active_role_appears_once(self):
        listings = [
            role("Earlier", ["Winter 2027"]),
            role("Later", ["Winter 2027"], 2),
            role("Two terms", ["Winter 2027", "Spring 2027"]),
            role("Off season and summer", ["Summer 2026", "Fall 2026"]),
            role("Closed", ["Spring 2027"], active=False),
        ]
        output = create_category_table(listings, "Hardware Engineering", off_season=True)
        self.assertIn("### Winter 2027 (2)", output)
        self.assertLess(output.index("Later"), output.index("Earlier"))
        self.assertIn("### Fall 2026 (1)", output)
        self.assertIn("### Multiple terms (1)", output)
        self.assertIn("Winter 2027, Spring 2027", output)
        self.assertNotIn("### Spring 2027", output)
        self.assertGreater(output.index("Closed"), output.index("<details>"))
        for listing in listings:
            self.assertEqual(output.count(listing["title"]), 1)

    def test_summer_stays_together(self):
        output = create_category_table([role("Summer", ["Summer 2027"])], "Hardware Engineering", active_only=True)
        self.assertNotIn("### ", output)
        self.assertEqual(output.count("<table>"), 1)
