"""Forest theme: palette + injectable CSS.

Ported from ToHeinAC/local_summarizer (Apache-2.0) so both apps share a look.
Colors mirror ``.streamlit/config.toml``; the CSS below re-asserts them because
Streamlit's config alone does not reach every widget.

Trimmed to the widgets this app actually uses: link buttons (the Open action),
bordered containers (the app cards), captions and headings. The summarizer's
uploader/download/progress rules are intentionally absent, as is its
``sidebar_bg`` — this app has no sidebar. ``config.toml`` still carries
``secondaryBackgroundColor``, which Streamlit's own shell uses.
"""

from __future__ import annotations

FOREST = {
    "bg": "#f6f7f2",
    "widget_bg": "#ffffff",
    "text": "#1a1f1c",
    "text_muted": "#5a6b5e",
    "primary": "#234637",
    "border": "#d4dbd6",
    "hover": "rgba(35,70,55,0.10)",
    "offline": "#9aa8a0",
}

_FONTS = (
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600"
    "&family=Libre+Baskerville:ital,wght@0,400;0,700;1,400&display=swap"
)


def build_css(t: dict = FOREST) -> str:
    """Return the ``<style>`` block for the given palette."""
    return f"""
    <style>
    @import url('{_FONTS}');

    html, body {{
        font-family: 'Inter', system-ui, sans-serif;
        font-size: 15px;
    }}
    /* Catch ALL elements' color — overrides Streamlit's inline textColor from
       config.toml. Do NOT set font-family here: it breaks icon ligatures. */
    .stApp, .stApp * {{
        color: {t['text']} !important;
    }}
    [data-testid="stIconMaterial"],
    span.material-icons,
    span.material-icons-outlined,
    .material-symbols-rounded,
    .material-symbols-outlined,
    [class*="material-symbols"] {{
        font-family: 'Material Symbols Rounded', 'Material Icons' !important;
    }}

    .stApp {{ background-color: {t['bg']} !important; }}
    [data-testid="block-container"],
    [data-testid="stVerticalBlock"],
    section.main > div {{
        background-color: {t['bg']} !important;
    }}

    h1, h2, h3 {{
        font-family: 'Libre Baskerville', Georgia, serif !important;
        font-weight: 700;
    }}
    /* Compact headings: the whole directory should fit one screen. Streamlit's
       own heading rules outrank plain selectors, hence !important. */
    h1, h2, h3 {{ line-height: 1.3 !important; }}
    h1 {{ font-size: 1.9rem !important; padding: 0.25rem 0 !important; }}
    h2 {{ font-size: 1.3rem !important; padding: 0.25rem 0 0.75rem !important; }}
    h3 {{ font-size: 1.1rem !important; padding: 0.25rem 0 0.75rem !important; }}
    [data-testid="stVerticalBlock"] {{ gap: 0.5rem !important; }}

    /* Link buttons are this app's primary action (Open). Streamlit renders them
       as <a>, so they need their own rules — .stButton does not reach them. */
    .stLinkButton > a {{
        border-radius: 6px !important;
        font-weight: 500 !important;
        text-transform: none !important;
        font-size: 0.875rem !important;
        border: 1px solid {t['border']} !important;
        background-color: {t['widget_bg']} !important;
        transition: background-color 0.15s ease, box-shadow 0.15s ease !important;
    }}
    .stLinkButton > a:hover {{
        background-color: {t['hover']} !important;
        box-shadow: 0 1px 4px rgba(0,0,0,0.15) !important;
    }}
    .stLinkButton > a[kind="primary"],
    .stLinkButton > a[kind="primary"]:hover {{
        background-color: {t['primary']} !important;
        border-color: {t['primary']} !important;
    }}
    /* The label lives in a nested <p>, which `.stApp *` would paint dark. */
    .stLinkButton > a[kind="primary"],
    .stLinkButton > a[kind="primary"] * {{
        color: #ffffff !important;
    }}
    /* A disabled link button marks an offline app: mute it, kill the pointer. */
    .stLinkButton > a[disabled],
    .stLinkButton > a[disabled] * {{
        color: {t['offline']} !important;
        background-color: {t['bg']} !important;
        border-color: {t['border']} !important;
        cursor: not-allowed !important;
        pointer-events: none !important;
    }}

    /* App cards */
    [data-testid="stVerticalBlockBorderWrapper"] > div {{
        border-color: {t['border']} !important;
        background-color: {t['widget_bg']} !important;
    }}

    /* Equal card heights: a longer hint wraps to more lines, which would
       otherwise leave the shorter card stunted next to it. Stretch every card
       in a row to the tallest one, then push the Open button to the bottom so
       the buttons line up. Flex growth, not a fixed px value — the text
       decides. Streamlit 1.59 DOM:
       stColumn > stVerticalBlock > stLayoutWrapper > stVerticalBlock (card).
       No height: 100% on stColumn — a non-auto height disables the stretch. */
    [data-testid="stHorizontalBlock"] {{ align-items: stretch !important; }}
    [data-testid="stColumn"],
    [data-testid="stColumn"] > [data-testid="stVerticalBlock"],
    [data-testid="stColumn"] [data-testid="stLayoutWrapper"],
    [data-testid="stColumn"] [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {{
        display: flex !important;
        flex-direction: column !important;
    }}
    [data-testid="stColumn"] > [data-testid="stVerticalBlock"],
    [data-testid="stColumn"] [data-testid="stLayoutWrapper"],
    [data-testid="stColumn"] [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {{
        flex: 1 1 auto !important;
    }}
    [data-testid="stColumn"] [data-testid="stElementContainer"]:has(.stLinkButton) {{
        margin-top: auto !important;
    }}

    /* The hint (the caption right after the card's h3 title) always reserves
       two lines, so a one-line hint does not make its card shorter than the
       cards in other panels. Longer hints still grow; nothing is clipped.
       On the <p>, not the container: the <p> carries a bottom margin that the
       container cancels with a negative one, so only the <p> counts lines. */
    [data-testid="stElementContainer"]:has(h3) + [data-testid="stElementContainer"]
    [data-testid="stCaptionContainer"] p {{
        line-height: 1.5 !important;
        min-height: 3em !important;
    }}

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] * {{ color: {t['text_muted']} !important; }}

    [data-testid="stAlert"], [data-testid="stAlert"] * {{ color: {t['text']} !important; }}

    hr {{ border: none; border-top: 1px solid {t['border']}; margin: 1.25rem 0; }}

    [data-testid="stMainBlockContainer"], .block-container {{
        padding-top: 4rem !important;
        padding-bottom: 1rem !important;
    }}
    </style>
    """
