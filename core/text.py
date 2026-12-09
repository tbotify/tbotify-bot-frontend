from html import escape


def esc(value: object) -> str:
    return escape(str(value), quote=False)


def bold(safe_html: str) -> str:
    return f"<b>{safe_html}</b>"


def link(title: str, url: str) -> str:
    return f'<a href="{escape(url, quote=True)}">{esc(title)}</a>'