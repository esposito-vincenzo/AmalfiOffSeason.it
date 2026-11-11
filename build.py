#!/usr/bin/env python3
"""Builds the Amalfi Off Season static site into public/ from episodes.json."""
import datetime
import html
import json
import os
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).parent
PUBLIC = ROOT / "public"
BRAND = ROOT / "brand"
CHANNEL = "https://www.youtube.com/@AmalfiOffSeason"
SUBSCRIBE = CHANNEL + "?sub_confirmation=1"
EMAIL = "amalfioffseason@gmail.com"
SCHEDULE = "A new episode every Friday at 3 pm, Italian time."
# Scrive la data del prossimo venerdì alle 15 (ora italiana) negli elementi con data-next-friday.
NEXT_FRIDAY_JS = """<script>
(() => {
  const parts = Object.fromEntries(new Intl.DateTimeFormat("en-GB", {timeZone: "Europe/Rome", weekday: "short",
    year: "numeric", month: "numeric", day: "numeric", hour: "numeric", hourCycle: "h23"})
    .formatToParts(new Date()).map(p => [p.type, p.value]));
  const today = new Date(Date.UTC(+parts.year, parts.month - 1, +parts.day));
  let days = (5 - today.getUTCDay() + 7) % 7;
  if (days === 0 && +parts.hour >= 15) days = 7;
  today.setUTCDate(today.getUTCDate() + days);
  const label = days === 0 ? "today" : "on " + today.toLocaleDateString("en-GB",
    {timeZone: "UTC", weekday: "long", day: "numeric", month: "long"});
  document.querySelectorAll("[data-next-friday]").forEach(el => { el.textContent = label; });
})();
</script>"""
FONTS = (
    "https://fonts.googleapis.com/css2?family=Libre+Baskerville:ital,wght@0,400;0,700;1,400"
    "&family=Mulish:wght@400;600;700&display=swap"
)
e = html.escape


def page(title, description, body, prefix=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="icon" href="{prefix}assets/logo.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{prefix}assets/styles.css">
</head>
<body>
<header class="bar">
  <a class="brand" href="{prefix or './'}"><img src="{prefix}assets/logo.svg" alt="" width="40" height="40">Amalfi Off Season</a>
  <a class="button small" href="{SUBSCRIBE}" rel="noopener">Subscribe</a>
</header>
{body}
<footer class="footer">
  <p>Illustrated documentaries about the Amalfi Coast. Sources are linked with every story.</p>
  <p><a href="{CHANNEL}" rel="noopener">YouTube</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</footer>
</body>
</html>
"""


def player(ep):
    return (
        f'<div class="player"><iframe src="https://www.youtube-nocookie.com/embed/{e(ep["youtube_id"])}" '
        f'title="{e(ep["title"])}" loading="lazy" allowfullscreen '
        'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" '
        'referrerpolicy="strict-origin-when-cross-origin"></iframe></div>'
    )


def card(ep, number):
    ready = bool(ep["youtube_id"])
    has_page = bool(ep["story"]) or ready
    status = "Watch now" if ready else ("Coming soon" if ep["title"] else "In research")
    title = ep["title"] or "Story to be announced"
    inner = (
        f'<span class="num">{number:02d}</span><span class="town">{e(ep["town"])}</span>'
        f'<strong>{e(title)}</strong><span class="teaser">{e(ep["teaser"])}</span>'
        f'<span class="status{" live" if ready else ""}">{status}</span>'
    )
    if has_page:
        return f'<a class="card" href="stories/{e(ep["slug"])}.html">{inner}</a>'
    return f'<div class="card muted">{inner}</div>'


def shorts_section(shorts):
    now = datetime.datetime.now(datetime.timezone.utc)
    items = []
    for short in reversed(shorts):
        slug = e(short["slug"])
        hidden = " hidden" if datetime.datetime.fromisoformat(short["publish_at"]) > now else ""
        items.append(
            f'<li class="short" data-publish="{e(short["publish_at"])}"{hidden}>'
            f'<a href="https://www.youtube.com/shorts/{e(short["youtube_id"])}" rel="noopener">'
            f'<video src="assets/shorts/{slug}.mp4" poster="assets/shorts/{slug}.jpg" width="540" height="960" '
            'muted playsinline preload="metadata" aria-hidden="true"></video>'
            f'<span class="short-title">{e(short["title"])}</span></a></li>'
        )
    return f"""<section class="wrap shorts" aria-label="Latest Shorts">
  <h2>Latest Shorts</h2>
  <p class="intro">Short stories from the coast, illustrated with AI. They play silently here: open one to watch it with sound on YouTube.</p>
  <ul class="shorts-track">
{chr(10).join(items)}
  </ul>
  <div class="shorts-controls">
    <button class="shorts-prev" type="button" aria-label="Previous Short"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 8 12l7 7"/></svg></button>
    <button class="shorts-toggle" type="button" aria-label="Pause the Shorts"><svg class="icon-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg><svg class="icon-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l11 7-11 7z"/></svg></button>
    <button class="shorts-next" type="button" aria-label="Next Short"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>
    <span class="shorts-count" aria-live="off"></span>
  </div>
  <script src="assets/shorts.js" defer></script>
</section>"""


def next_up(episodes):
    upcoming = [ep for ep in episodes if not ep["youtube_id"] and ep["title"]]
    if not upcoming:
        return ""
    ep = upcoming[0]
    return (
        f'<p class="next">Next episode: <strong>{e(ep["title"])}</strong> ({e(ep["town"])}), '
        '<span data-next-friday>on Friday</span> at 3 pm, Italian time.</p>'
    )


def home(episodes, shorts):
    live = [ep for ep in episodes if ep["youtube_id"]]
    if live:
        featured = (
            f'<section class="wrap feature"><h2>Latest episode</h2>{player(live[-1])}'
            f'<p class="feature-title"><a href="stories/{e(live[-1]["slug"])}.html">{e(live[-1]["title"])}</a></p>'
            f'{next_up(episodes)}{NEXT_FRIDAY_JS}</section>'
        )
    else:
        featured = (
            '<section class="wrap notice"><h2>The first episode is on its way</h2>'
            "<p>Subscribe on YouTube and you will see it as soon as it is out.</p>"
            f'<a class="button" href="{SUBSCRIBE}" rel="noopener">Subscribe on YouTube</a></section>'
        )
    cards = "\n".join(card(ep, i) for i, ep in enumerate(episodes, 1))
    body = f"""<section class="hero">
  <div class="hero-text">
    <h1>Amalfi Off Season</h1>
    <p class="lede">The stories that stay when the crowds go home.</p>
    <p class="schedule">{SCHEDULE}</p>
    <a class="button" href="{CHANNEL}" rel="noopener">Watch on YouTube</a>
  </div>
</section>
{shorts_section(shorts)}
{featured}
<section class="wrap">
  <h2>13 Towns, One Winter</h2>
  <p class="intro">Every town on the Amalfi Coast, one true story each. {SCHEDULE}</p>
  <div class="grid">
{cards}
  </div>
</section>
<section class="wrap about">
  <h2>About</h2>
  <p>Most visitors see the Amalfi Coast for a day. Amalfi Off Season tells what stays behind: forgotten disasters, medieval merchants and the people who shaped these towns.</p>
  <p>Our documentaries are illustrated and narrated with the help of AI, and the research and scripts are checked against the sources linked with every story. If we get something wrong, tell us and we will correct it.</p>
</section>"""
    return page(
        "Amalfi Off Season",
        "Illustrated documentaries about the Amalfi Coast: 13 towns, one true story each.",
        body,
    )


def story(ep):
    video = player(ep) if ep["youtube_id"] else f'<p class="notice-inline">The video for this story is coming soon. {SCHEDULE}</p>'
    paragraphs = "".join(f"<p>{e(p)}</p>" for p in ep["story"])
    sources = "".join(
        f'<li><a href="{e(url)}" rel="noopener">{e(name)}</a></li>' for name, url in ep["sources"]
    )
    sources_block = f'<h2>Sources</h2><ul class="sources">{sources}</ul>' if sources else ""
    body = f"""<article class="wrap story">
  <p class="eyebrow">{e(ep["town"])}</p>
  <h1>{e(ep["title"] or ep["town"])}</h1>
  {video}
  {paragraphs}
  {sources_block}
  <p class="actions"><a class="button" href="{CHANNEL}" rel="noopener">More on YouTube</a> <a class="button ghost" href="../">All stories</a></p>
</article>"""
    return page(f'{ep["title"] or ep["town"]} | Amalfi Off Season', ep["teaser"] or ep["town"], body, "../")


def hero_art():
    svg = (BRAND / "banner-2560x1440.svg").read_text()
    svg = re.sub(r"<text.*?</text>", "", svg, flags=re.S)
    svg = svg.replace('viewBox="0 0 2560 1440"', 'viewBox="0 200 2560 790"', 1)
    return svg.replace('width="2560" height="1440"', 'preserveAspectRatio="xMidYMid slice"', 1)


def released(episodes):
    """Un episodio programmato resta "in arrivo" finché non arriva la sua ora di uscita.

    Il sito viene ricostruito ogni giorno dopo le 15 (vedi .github/workflows/deploy.yml),
    quindi l'episodio compare da solo. SHOW_SCHEDULED=1 lo mostra subito, per l'anteprima.
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    out = []
    for ep in episodes:
        ep = dict(ep)
        due = ep.get("publish_at")
        if due and datetime.datetime.fromisoformat(due) > now and not os.environ.get("SHOW_SCHEDULED"):
            ep["youtube_id"] = ""
        out.append(ep)
    return out


def main():
    episodes = released(json.loads((ROOT / "episodes.json").read_text()))
    shorts = json.loads((ROOT / "shorts.json").read_text())
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    (PUBLIC / "assets").mkdir(parents=True)
    (PUBLIC / "stories").mkdir()
    shutil.copy(ROOT / "styles.css", PUBLIC / "assets" / "styles.css")
    shutil.copy(ROOT / "shorts.js", PUBLIC / "assets" / "shorts.js")
    shutil.copytree(ROOT / "shorts", PUBLIC / "assets" / "shorts")
    shutil.copy(BRAND / "logo-800.svg", PUBLIC / "assets" / "logo.svg")
    (PUBLIC / "assets" / "hero.svg").write_text(hero_art())
    (PUBLIC / "index.html").write_text(home(episodes, shorts))
    for ep in episodes:
        if ep["story"] or ep["youtube_id"]:
            (PUBLIC / "stories" / f'{ep["slug"]}.html').write_text(story(ep))


main()
