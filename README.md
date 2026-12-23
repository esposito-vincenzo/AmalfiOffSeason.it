<div align="center">

<img src="brand/logo-800.svg" alt="Amalfi Off Season" width="160">

# Amalfi Off Season

**The stories that stay when the crowds go home.**

The website of the **Amalfi Off Season** YouTube channel: illustrated documentaries in English about the Amalfi Coast, one true story for each of its thirteen towns.

[**🌐 Visit the live site**](https://esposito-vincenzo.it/AmalfiOffSeason.it/) · [**▶️ Watch on YouTube**](https://www.youtube.com/@AmalfiOffSeason)

![Python](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)
![HTML](https://img.shields.io/badge/HTML_&_CSS-static-e34f26?logo=html5&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-vanilla-f7df1e?logo=javascript&logoColor=black)
![Deploy](https://img.shields.io/badge/deploy-GitHub_Pages-222222?logo=githubpages&logoColor=white)

</div>

---

## The project

Most visitors see the Amalfi Coast for a day. **Amalfi Off Season** tells what stays behind: forgotten disasters, medieval merchants and the people who shaped these towns.

The first series, **13 Towns, One Winter**, gives each town one episode:

| What | When |
|---|---|
| **Episode** (about 6 to 9 minutes) | Every Friday at 3 pm, Italian time |
| **Shorts** (10 to 20 seconds, taken from the week's episode) | Tuesday, Wednesday and Thursday at 3 pm |

Episodes are illustrated and narrated with the help of AI. Every script is checked against published sources, and the sources are linked on the site.

## Features

- **Latest episode** on the home page, with the video embedded from YouTube and a "Next episode" line that shows the date of the coming Friday in the visitor's browser.
- **One page per story**, with a short written version and its sources.
- **Shorts carousel** that plays silent previews automatically, pauses when it scrolls out of view and respects `prefers-reduced-motion`.
- **Scheduled releases**: episodes and Shorts can be added before they come out. They stay hidden, or marked "coming soon", until their `publish_at` time.
- **Daily rebuild** just after 3 pm Italian time, so scheduled content appears on its own without a new push.
- **No frameworks and no dependencies**: one Python script writes plain HTML, and the only JavaScript is the carousel and the release-date line.

## Tech

- [Python 3](https://www.python.org/) standard library only: `build.py` turns the JSON data into static HTML.
- Hand-written HTML and CSS, with [Libre Baskerville](https://fonts.google.com/specimen/Libre+Baskerville) and [Mulish](https://fonts.google.com/specimen/Mulish) from Google Fonts.
- Vanilla JavaScript for the Shorts carousel (`shorts.js`).
- [GitHub Actions](https://docs.github.com/actions) and [GitHub Pages](https://pages.github.com/) for building and hosting.
- YouTube's privacy-enhanced embed (`youtube-nocookie.com`) for the videos.

## Quick start

Requirements: **Python 3.10+**.

```bash
git clone https://github.com/esposito-vincenzo/AmalfiOffSeason.it.git
cd AmalfiOffSeason.it
python3 build.py
python3 -m http.server 8123 --directory public
```

The site is available at **http://localhost:8123/**.

| Command | Description |
|---|---|
| `python3 build.py` | Builds the site into `public/` |
| `SHOW_SCHEDULED=1 python3 build.py` | Builds it as if every scheduled episode were already out |
| `python3 -m http.server 8123 --directory public` | Serves the build locally |

On `localhost` the carousel also shows Shorts that are not out yet, so they can be checked before release.

## Project structure

```
AmalfiOffSeason.it/
├── .github/workflows/deploy.yml   # Build and publish on push, plus a daily rebuild
├── brand/                         # Logo and channel banner (SVG)
├── shorts/                        # Silent 540×960 previews and posters for the carousel
├── build.py                       # Static site generator
├── episodes.json                  # The 13 episodes: titles, videos, stories, sources
├── shorts.json                    # The Shorts shown in the carousel
├── shorts.js                      # Carousel behaviour
└── styles.css                     # Colours, fonts and layout
```

## Adding content

### A new episode
Edit the episode's entry in [`episodes.json`](episodes.json):

- `youtube_id`: the ID from the YouTube link (the part after `youtu.be/`);
- `publish_at`: the release time, for example `2026-11-13T15:00:00+01:00`;
- `story`: a few paragraphs for the story page;
- `sources`: a list of `[name, url]` pairs.

Until `publish_at`, the home page announces the episode as "Next episode" and its page says the video is coming soon.

### A new Short
1. Add a silent 540×960 MP4 and a JPG poster with the same name to [`shorts/`](shorts/).
2. Add an entry to [`shorts.json`](shorts.json) with `slug`, `title`, `youtube_id` and `publish_at`.

### Colours and fonts
The palette and fonts are CSS variables at the top of [`styles.css`](styles.css): `--night` (deep teal `#10303A`), `--sea` (`#0A2028`), `--stone` (limestone cream `#EDE4D0`), `--lemon` (`#F4C430`), `--display` and `--text`.

## Deploy

The site is published on **GitHub Pages** by the workflow in [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml):

| Trigger | When |
|---|---|
| Push to `main` | Every change is built and published |
| Schedule | Every day at 13:05 and 14:05 UTC, just after 3 pm in Italy with or without daylight saving time |
| Manual | From the Actions tab (`workflow_dispatch`) |

GitHub pauses scheduled workflows in repositories with no activity for 60 days; a push re-enables them.

## Roadmap

- [x] Home page, story pages and Shorts carousel
- [x] Scheduled releases with a daily rebuild
- [ ] Story pages for all 13 towns
- [ ] Custom domain (`amalfioffseason.it`)
- [ ] Newsletter or notifications for new episodes

## License

© Amalfi Off Season. All rights reserved. The code, texts, illustrations and videos may not be reused without permission.
