# Amalfi Off Season

Static site for the Amalfi Off Season YouTube channel.

## Add a video

1. Put the YouTube ID of the episode in `episodes.json`.
2. Push to `main`: GitHub Actions builds the site and publishes it.

## Preview locally

```bash
python3 build.py && python3 -m http.server 8123 --directory public
```
