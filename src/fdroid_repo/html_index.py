from __future__ import annotations

import html
from datetime import UTC, datetime
from importlib import resources
from pathlib import Path
from string import Template
from urllib.parse import quote

from fdroid_repo.models import BuiltAppSummary

STATIC_ASSETS = ("styles.css",)


def _load_template(name: str) -> Template:
    content = resources.files("fdroid_repo").joinpath("templates", name).read_text(encoding="utf-8")
    return Template(content)


def copy_landing_assets(output_dir: Path) -> None:
    templates_dir = resources.files("fdroid_repo").joinpath("templates")
    for asset_name in STATIC_ASSETS:
        content = templates_dir.joinpath(asset_name).read_text(encoding="utf-8")
        (output_dir / asset_name).write_text(content, encoding="utf-8")


def render_not_found_html(repo_name: str) -> str:
    template = _load_template("404.html")
    return template.substitute(repo_name=html.escape(repo_name))


def render_landing_html(
    repo_name: str,
    repo_description: str,
    repo_url: str,
    fingerprint: str | None,
    apps: list[BuiltAppSummary],
    repo_icon_relpath: str | None = None,
) -> str:
    escaped_name = html.escape(repo_name)
    escaped_desc = html.escape(repo_description)
    escaped_url = html.escape(repo_url)

    if repo_icon_relpath:
        escaped_repo_icon = html.escape(repo_icon_relpath)
        favicon_tag = f'\n  <link rel="icon" type="image/png" href="repo/{escaped_repo_icon}">'
        repo_icon_html = (
            f'<img class="repo-icon" src="repo/{escaped_repo_icon}" '
            f'alt="{escaped_name} icon">'
        )
    else:
        favicon_tag = ""
        repo_icon_html = ""

    if fingerprint:
        fdroid_link = f"https://fdroid.link/#{quote(repo_url, safe=':/')}?fingerprint={fingerprint}"
        fp_formatted = " ".join(
            fingerprint[i : i + 4] for i in range(0, len(fingerprint), 4)
        )
        fp_block = (
            f'<div class="meta-row"><span class="label">SHA-256 Fingerprint</span>'
            f'<code class="fingerprint">{html.escape(fp_formatted)}</code></div>'
        )
        add_btn = (
            f'<a class="btn primary" href="{html.escape(fdroid_link)}">'
            f"Add to F-Droid</a>"
        )
    else:
        fp_block = ""
        add_btn = ""

    card_template = _load_template("app_card.html")
    cards_html: list[str] = []
    for app in apps:
        icon_html = (
            f'<img class="app-icon" src="repo/{html.escape(app.icon_relpath)}" '
            f'alt="{html.escape(app.display_name)} icon">'
            if app.icon_relpath
            else '<div class="app-icon placeholder">APK</div>'
        )
        badges: list[str] = []
        if app.current_version:
            badges.append(
                f'<span class="badge stable">Stable: v{html.escape(app.current_version)}</span>'
            )
        for beta in app.beta_tags:
            badges.append(f'<span class="badge beta">Beta: {html.escape(beta)}</span>')
        if app.license_name:
            badges.append(f'<span class="badge neutral">{html.escape(app.license_name)}</span>')

        versions_list = ", ".join(
            html.escape(t) for t in (*app.beta_tags, *app.stable_tags)
        )
        source_link = (
            f'<a href="{html.escape(app.source_code)}">Source Code</a>'
            if app.source_code
            else html.escape(app.repo)
        )
        summary_text = html.escape(
            app.summary or "Android application hosted in hddq's F-Droid repo."
        )
        cards_html.append(
            card_template.substitute(
                icon_html=icon_html,
                display_name=html.escape(app.display_name or app.app_id),
                app_id=html.escape(app.app_id),
                summary_text=summary_text,
                badges_html="".join(badges),
                versions_list=versions_list or "none",
                source_link=source_link,
            )
        )

    app_count_label = f"{len(apps)} app" if len(apps) == 1 else f"{len(apps)} apps"
    updated_utc = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    index_template = _load_template("index.html")
    return index_template.substitute(
        repo_name=escaped_name,
        repo_description=escaped_desc,
        repo_url=escaped_url,
        favicon_tag=favicon_tag,
        repo_icon_html=repo_icon_html,
        add_btn=add_btn,
        fp_block=fp_block,
        app_count_label=app_count_label,
        cards_html="\n".join(cards_html),
        updated_utc=updated_utc,
    )
