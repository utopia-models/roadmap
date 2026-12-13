# Roadmap

What we're building for developers who run AI coding agents: [Eagle Eye](https://eagleeye.sh),
[Eagle Live](https://github.com/utopia-models/eagle-live), the ALL HOURS stream and the hardware track.

**Live:** https://roadmap.utopiamodels.ai

## Vote

Every card on the roadmap is an issue in this repo. Add a 👍 reaction to vote, and click *Subscribe* to hear when it
ships. Have an idea? [Open an issue](https://github.com/utopia-models/roadmap/issues/new?template=idea.md).

## How it works

- `items.json` holds every item: stage (under consideration, in progress, shipped), product, copy, and its issue number.
- `build.py` (Python standard library only) reads the 👍 counts from the GitHub API and renders `_site/index.html`
  from `index.template.html`. The page also refreshes counts in the browser with one public API call.
- `.github/workflows/pages.yml` rebuilds and deploys to GitHub Pages on every push, every issue change, and hourly.

```bash
python3 build.py && python3 -m http.server -d _site 8000
```

Layout copied from [PostHog's public roadmap](https://posthog.com/roadmap).
