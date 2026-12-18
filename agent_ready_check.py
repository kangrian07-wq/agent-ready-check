#!/usr/bin/env python3
"""Check whether a website is ready for AI agents.

Agents increasingly read sites through machine-readable declarations
instead of scraping HTML. This checks the public signals:

  - /llms.txt                     guidance for LLM crawlers
  - /.well-known/agent-manifest.json
  - /.well-known/wab.json         Web Agent Bridge manifest
  - /robots.txt                   rules for AI crawlers (GPTBot, ClaudeBot…)
  - /sitemap.xml

Usage:  python3 agent_ready_check.py example.com [--json]
Standard library only. Public reads only; nothing is submitted anywhere.
"""
import argparse
import json
import re
import sys
import urllib.request

AI_BOTS = ["GPTBot", "ClaudeBot", "anthropic-ai", "CCBot", "Google-Extended",
           "PerplexityBot", "Bytespider", "meta-externalagent"]
CHECKS = [
    ("llms_txt", "/llms.txt"),
    ("agent_manifest", "/.well-known/agent-manifest.json"),
    ("wab_manifest", "/.well-known/wab.json"),
    ("robots_txt", "/robots.txt"),
    ("sitemap", "/sitemap.xml"),
]


def fetch(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": "agent-ready-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(200_000).decode("utf-8", "replace")
    except Exception as exc:  # HTTPError, URLError, timeout…
        code = getattr(exc, "code", None)
        return code, ""


def robots_ai_rules(text):
    """Return {bot: 'allowed'|'blocked'} for AI bots named in robots.txt."""
    rules, agents = {}, []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        if key.lower() == "user-agent":
            agents = [value]
        elif key.lower() == "disallow" and value == "/":
            for agent in agents:
                rules[agent] = "blocked"
        elif key.lower() == "allow":
            for agent in agents:
                rules.setdefault(agent, "allowed")
    return {bot: rules[bot] for bot in AI_BOTS if bot in rules}


def check(domain, fetcher=fetch):
    domain = re.sub(r"^https?://", "", domain).strip("/")
    base = f"https://{domain}"
    results = {}
    for name, path in CHECKS:
        status, body = fetcher(base + path)
        results[name] = {"url": base + path, "status": status,
                         "found": status == 200 and bool(body.strip())}
        if name == "robots_txt" and results[name]["found"]:
            results[name]["ai_bots"] = robots_ai_rules(body)
        if name.endswith("manifest") and results[name]["found"]:
            try:
                results[name]["valid_json"] = isinstance(json.loads(body), dict)
            except ValueError:
                results[name]["valid_json"] = False
    score = sum(20 for r in results.values() if r["found"])
    return {"domain": domain, "score": score, "checks": results}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("domain", help="e.g. example.com")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    result = check(args.domain)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['domain']}: agent-readiness {result['score']}/100")
        for name, r in result["checks"].items():
            mark = "yes" if r["found"] else "no "
            print(f"  [{mark}] {name:<15} {r['url']} (HTTP {r['status']})")
            if r.get("ai_bots"):
                print(f"        AI crawler rules: {r['ai_bots']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
