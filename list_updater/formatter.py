"""Table and markdown formatting functions."""

import re
from datetime import datetime
from html import escape
from typing import Any
from urllib.parse import quote, urlsplit

from list_updater.constants import FAANG_PLUS, LONG_APPLY_BUTTON, SHORT_APPLY_BUTTON, SQUARE_SIMPLIFY_BUTTON

type Listing = dict[str, Any]


def get_locations(listing: Listing) -> str:
    """Format locations for display in the table.

    Args:
        listing: A listing dictionary.

    Returns:
        HTML-formatted location string.
    """
    locations = "<br>".join(escape(place) for place in listing["locations"])
    if len(listing["locations"]) <= 3:
        return locations
    num = str(len(listing["locations"])) + " locations"
    return f"<details><summary><strong>{num}</strong></summary>{locations}</details>"


def get_sponsorship(listing: Listing) -> str:
    """Get sponsorship indicator emoji.

    Args:
        listing: A listing dictionary.

    Returns:
        Emoji string for sponsorship status.
    """
    if listing["sponsorship"] == "Does Not Offer Sponsorship":
        return " 🛂"
    elif listing["sponsorship"] == "U.S. Citizenship is Required":
        return " 🇺🇸"
    return ""


def _listing_href(raw: str, tracking: str) -> str:
    """Add tracking before the fragment and escape the complete HTML attribute."""
    raw = raw.strip()
    if re.search(r"""[\s<>"\\]""", raw):
        return ""
    try:
        url = urlsplit(raw)
        if url.scheme not in {"http", "https"} or not url.hostname or url.username is not None:
            return ""
    except ValueError:
        return ""
    query = f"{url.query}&{tracking}" if url.query else tracking
    return escape(url._replace(query=query).geturl())


def get_link(listing: Listing) -> str:
    """Generate the application link HTML.

    Args:
        listing: A listing dictionary.

    Returns:
        HTML string with application button(s).
    """
    if not listing["active"]:
        return "🔒"

    link = _listing_href(listing["url"], "utm_source=Simplify&ref=Simplify")
    if not link:
        return "—"

    if listing["source"] != "Simplify":
        # Non-Simplify jobs: single button, centered with smaller width to prevent wrapping
        return f'<div align="center"><a href="{link}"><img src="{LONG_APPLY_BUTTON}" width="80" alt="Apply"></a></div>'

    # Simplify jobs: two buttons with smaller widths to prevent wrapping
    simplify_link = f"https://simplify.jobs/p/{quote(str(listing['id']), safe='')}?utm_source=GHList"
    return (
        f'<div align="center">'
        f'<a href="{link}"><img src="{SHORT_APPLY_BUTTON}" width="50" alt="Apply"></a> '
        f'<a href="{simplify_link}"><img src="{SQUARE_SIMPLIFY_BUTTON}" width="26" alt="Simplify"></a>'
        f"</div>"
    )


def convert_markdown_to_html(text: str) -> str:
    """Convert markdown formatting to HTML for proper rendering in HTML table cells.

    Args:
        text: Markdown-formatted text.

    Returns:
        HTML-formatted text.
    """
    # Convert **bold** to <strong>bold</strong>
    text = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", text)

    # Convert [link text](url) to <a href="url">link text</a>
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)

    return text


def get_minimal_css() -> str:
    """Return minimal CSS for basic table functionality.

    Returns:
        CSS style string.
    """
    return """
<!-- Minimal table styling for better readability -->
<style>
table { border-collapse: collapse; width: 100%; }
th { text-align: left; font-weight: bold; }
.td-center { text-align: center; }
</style>

"""


def create_md_table(listings: list[Listing], off_season: bool = False) -> str:
    """Create an HTML table from listings.

    Args:
        listings: List of listing dictionaries.
        off_season: Whether this is for off-season listings (includes terms column).

    Returns:
        HTML table string.
    """
    # Create clean HTML table with minimal styling
    table = "<table>\n<thead>\n<tr>\n"

    if off_season:
        table += "<th>Company</th>\n"
        table += "<th>Role</th>\n"
        table += "<th>Location</th>\n"
        table += "<th>Terms</th>\n"
        table += "<th>Application</th>\n"
        table += "<th>Age</th>\n"
    else:
        table += "<th>Company</th>\n"
        table += "<th>Role</th>\n"
        table += "<th>Location</th>\n"
        table += "<th>Application</th>\n"
        table += "<th>Age</th>\n"

    table += "</tr>\n</thead>\n<tbody>\n"

    prev_company = None
    prev_days_active = None

    for listing in listings:
        # Check if this is a FAANG+ company for fire emoji
        company_name = listing["company_name"]
        is_faang_plus = company_name.lower() in FAANG_PLUS

        company_url = _listing_href(listing.get("company_url", ""), "utm_source=GHList&utm_medium=company")
        company = escape(company_name)
        if company_url:
            company = f'<a href="{company_url}">{company}</a>'
        company = f"<strong>{company}</strong>"
        if is_faang_plus:
            company = f"🔥 {company}"

        location = get_locations(listing)

        # Check for advanced degree requirements and add graduation cap emoji
        title_with_degree_emoji = escape(listing["title"])

        # Check degrees field for advanced degree requirements
        degrees = listing.get("degrees", [])
        if degrees:
            # Check if only advanced degrees are required (no Bachelor's or Associate's)
            has_bachelors_or_associates = any(degree.lower() in ["bachelor's", "associate's"] for degree in degrees)
            has_advanced_degrees = any(degree.lower() in ["master's", "phd", "mba"] for degree in degrees)

            if has_advanced_degrees and not has_bachelors_or_associates:
                title_with_degree_emoji += " 🎓"

        # Also check title text for degree mentions
        title_lower = listing["title"].lower()
        if any(
            term in title_lower
            for term in ["master's", "masters", "master", "mba", "phd", "ph.d", "doctorate", "doctoral"]
        ):
            if "🎓" not in title_with_degree_emoji:
                title_with_degree_emoji += " 🎓"

        position = title_with_degree_emoji + get_sponsorship(listing)
        terms = ", ".join(escape(term) for term in listing["terms"])
        link = get_link(listing)

        # Calculate days active
        days_active = (datetime.now() - datetime.fromtimestamp(listing["date_posted"])).days
        days_active = max(days_active, 0)  # in case somehow negative
        if days_active == 0:
            days_display = "0d"
        elif days_active > 30:
            days_display = f"{days_active // 30}mo"
        else:
            days_display = f"{days_active}d"

        # Check if same company and same days active
        if prev_company == company_name and prev_days_active == days_active:
            company = "↳"
        else:
            prev_company = company_name
            prev_days_active = days_active

        # Create HTML table row
        table += "<tr>\n"

        if off_season:
            table += f"<td>{company}</td>\n"
            table += f"<td>{position}</td>\n"
            table += f"<td>{location}</td>\n"
            table += f"<td>{terms}</td>\n"
            table += f"<td>{link}</td>\n"
            table += f"<td>{days_display}</td>\n"
        else:
            table += f"<td>{company}</td>\n"
            table += f"<td>{position}</td>\n"
            table += f"<td>{location}</td>\n"
            table += f"<td>{link}</td>\n"
            table += f"<td>{days_display}</td>\n"

        table += "</tr>\n"

    table += "</tbody>\n</table>\n"
    return table
