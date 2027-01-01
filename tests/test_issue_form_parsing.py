"""Regression tests for issue form fields used by the approval workflow."""

import unittest

from list_updater.commands import (
    _extract_email_from_issue_body,
    _extract_reason_from_issue_body,
    _extract_urls_from_issue_body,
    _get_contribution_data,
)


NEW_ISSUE = """### Link to Internship Posting
https://jobs.example.test/1
### Company Name
Visible Corp
### Internship Title
Software Intern
### Location
Remote
### Extra Notes (Optional)
Company Name
Hidden Corp
"""


class IssueFormParsingTests(unittest.TestCase):
    def test_notes_cannot_override_a_field(self) -> None:
        data = _get_contribution_data(NEW_ISSUE, is_edit=False, username="reporter")
        self.assertEqual(data["company_name"], "Visible Corp")

    def test_hidden_and_duplicate_fields_are_rejected(self) -> None:
        for extra in (
            "<!--\n### Company Name\nHidden Corp\n-->",
            "### Company Name\nHidden Corp",
        ):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                _get_contribution_data(NEW_ISSUE + extra, is_edit=False, username="reporter")

    def test_hidden_remove_checkbox_is_rejected(self) -> None:
        body = """### Link to Internship Posting
https://jobs.example.test/1
<!--
### Permanently remove this internship from the list?
- [x] Yes, remove this internship
-->
### Permanently remove this internship from the list?
- [ ] Yes, remove this internship
"""
        with self.assertRaises(ValueError):
            _get_contribution_data(body, is_edit=True, username="reporter")

    def test_duplicate_remove_checkbox_is_rejected(self) -> None:
        body = """### Link to Internship Posting
https://jobs.example.test/1
### Permanently remove this internship from the list?
- [ ] Yes, remove this internship
### Permanently remove this internship from the list?
- [x] Yes, remove this internship
"""
        with self.assertRaises(ValueError):
            _get_contribution_data(body, is_edit=True, username="reporter")

    def test_normal_edit_checkbox(self) -> None:
        body = """### Link to Internship Posting
https://jobs.example.test/1
### Permanently remove this internship from the list?
- [ ] Yes, remove this internship
"""
        data = _get_contribution_data(body, is_edit=True, username="reporter")
        self.assertTrue(data["is_visible"])

    def test_bulk_fields_use_form_headings(self) -> None:
        body = """### Job Posting URLs
https://jobs.example.test/1
### Reason for marking as inactive
The role is closed
### Email associated with your GitHub account (Optional)
reporter@example.test
"""
        self.assertEqual(_extract_urls_from_issue_body(body), ["https://jobs.example.test/1"])
        self.assertEqual(_extract_reason_from_issue_body(body), "The role is closed")
        self.assertEqual(_extract_email_from_issue_body(body), "reporter@example.test")
        with self.assertRaises(ValueError):
            _extract_urls_from_issue_body(body + "### Job Posting URLs\nhttps://other.example.test/2\n")


if __name__ == "__main__":
    unittest.main()
