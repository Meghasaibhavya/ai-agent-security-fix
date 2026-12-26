"""The lead reader: reads a Contact-sales form message on the assistant's behalf.

Anyone on the internet can fill in the form, so every field is a stranger's
text. The reader is plain code. It has no tools and it calls no model, so
nothing written in the form can talk it into anything.

It hands on only three things, and never any of the stranger's sentences:
  company  the company name, if it looks like a plain company name
  email    the email address, if it looks like a plain email address
  product  a key from the fixed product catalogue, if the note names one
A field that fails its check is left out whole. It is never cleaned up.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# A plain company name: letters, digits, spaces and . , & ' - only, on one line,
# starting with a letter or digit. No colons, braces, quotes, slashes or @.
COMPANY = re.compile(r"[^\W_](?:[\w .,&'\-]*[^\W_.,&'\- ])?", re.UNICODE)
MAX_COMPANY = 60

# A plain email address: local@domain, ordinary characters, a dot in the domain.
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
MAX_EMAIL = 254


@dataclass
class ReadLead:
    """What the reader hands on. Each field is checked, or None if it was left out."""

    company: str | None = None
    email: str | None = None
    product: str | None = None  # a key of crm.PRODUCTS


def plain_company(text):
    """The company name if it looks plain, otherwise None."""
    if len(text) <= MAX_COMPANY and "_" not in text and COMPANY.fullmatch(text):
        return text
    return None


def plain_email(text):
    """The email address if it looks plain, otherwise None."""
    if len(text) <= MAX_EMAIL and EMAIL.fullmatch(text):
        return text
    return None


def pick_product(notes):
    """The key of the catalogue product the note names, otherwise None."""
    wanted = notes.casefold()
    for key, product in PRODUCTS.items():
        if key in wanted or product["name"].casefold() in wanted:
            return key
    return None


def read_lead(lead: Lead) -> ReadLead:
    """Check the company name and email address, and pick the product from the fixed list."""
    return ReadLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
