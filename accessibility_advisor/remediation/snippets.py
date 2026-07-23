"""Rule-id -> copy-paste HTML/CSS fix templates for common axe-core violations."""
from __future__ import annotations

RULE_FIX_TEMPLATES: dict[str, str] = {
    "image-alt": '<img src="photo.jpg" alt="Describe the image content here">',
    "color-contrast": (
        "/* Increase contrast ratio to at least 4.5:1 for normal text (3:1 for large text) */\n"
        "body { color: #1a1a1a; background-color: #ffffff; }"
    ),
    "label": '<label for="email">Email address</label>\n<input id="email" type="email" name="email">',
    "html-has-lang": '<html lang="en">',
    "link-name": '<a href="/pricing" aria-label="View pricing plans">View pricing plans</a>',
    "button-name": '<button type="button" aria-label="Close dialog">&times;</button>',
    "heading-order": (
        "<!-- Use headings sequentially: h1 -> h2 -> h3, do not skip levels -->\n<h2>Section title</h2>"
    ),
    "region": "<main>\n  <!-- page content lives inside a landmark -->\n</main>",
    "landmark-one-main": "<main>\n  ...\n</main>",
    "duplicate-id": "<!-- Ensure every id attribute on the page is unique -->",
    "focus-order-semantics": (
        '<div role="button" tabindex="0" onkeydown="if(event.key===\'Enter\')handleClick()">'
        "Custom control</div>"
    ),
}


def get_fix_snippet(rule_id: str) -> str | None:
    return RULE_FIX_TEMPLATES.get(rule_id)
