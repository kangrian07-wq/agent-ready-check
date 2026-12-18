# agent-ready-check

Is your website ready for AI agents?

Agents increasingly read sites through machine-readable declarations
instead of scraping HTML. This checks the public signals and scores them:

- `/llms.txt` — guidance for LLM crawlers
- `/.well-known/agent-manifest.json`
- `/.well-known/wab.json` — Web Agent Bridge manifest
- `/robots.txt` — rules naming AI crawlers (GPTBot, ClaudeBot, CCBot…)
- `/sitemap.xml`

## Try it in 1 minute

No dependencies. Python 3.9+.

```sh
python3 agent_ready_check.py example.com
python3 agent_ready_check.py yoursite.com --json
```

```text
example.com: agent-readiness 40/100
  [no ] llms_txt        https://example.com/llms.txt (HTTP 404)
  [no ] agent_manifest  https://example.com/.well-known/agent-manifest.json (HTTP 404)
  [yes] robots_txt      https://example.com/robots.txt (HTTP 200)
```

Public reads only — nothing is submitted or changed on the target site.

## Tests

```sh
python3 -m unittest -q
```

MIT licensed.
