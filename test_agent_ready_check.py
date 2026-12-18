import unittest

from agent_ready_check import check, robots_ai_rules

ROBOTS = """User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Allow: /

User-agent: *
Disallow: /admin
"""


def fake_fetcher(url):
    pages = {
        "/llms.txt": (200, "# Example\nGuidance for models."),
        "/.well-known/agent-manifest.json": (200, '{"name": "example"}'),
        "/.well-known/wab.json": (404, ""),
        "/robots.txt": (200, ROBOTS),
        "/sitemap.xml": (200, "<urlset/>"),
    }
    for path, result in pages.items():
        if url.endswith(path):
            return result
    return None, ""


class TestAgentReadyCheck(unittest.TestCase):
    def test_robots_rules(self):
        self.assertEqual(robots_ai_rules(ROBOTS),
                         {"GPTBot": "blocked", "ClaudeBot": "allowed"})

    def test_score_and_manifest(self):
        result = check("https://example.com/", fetcher=fake_fetcher)
        self.assertEqual(result["score"], 80)
        self.assertTrue(result["checks"]["agent_manifest"]["valid_json"])
        self.assertFalse(result["checks"]["wab_manifest"]["found"])


if __name__ == "__main__":
    unittest.main()
