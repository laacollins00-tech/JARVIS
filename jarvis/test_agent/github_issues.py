"""Minimal GitHub Issues API transport; no repository-code write permissions."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import (HTTPRedirectHandler, HTTPSHandler, ProxyHandler,
                            Request, build_opener)

REPO = "laacollins00-tech/JARVIS"
API = "https://api.github.com/repos/" + REPO
RESULT_MARKER = "<!-- JARVIS-TEST-AGENT-RESULT-V1 -->"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("GitHub API redirected unexpectedly")


class GithubIssueClient:
    """Issues read/write only. Token is supplied via process environment."""

    def __init__(self, token, *, opener=None):
        if not isinstance(token, str) or not 16 <= len(token) <= 512:
            raise ValueError("GitHub Issues token not configured")
        self.token = token
        # Never use system proxy settings to forward the token to a proxy.
        self.opener = opener or build_opener(ProxyHandler({}), NoRedirect(), HTTPSHandler())

    def call(self, method, path, payload=None):
        if method not in ("GET", "POST") or not path.startswith("/"):
            raise ValueError("Unsupported GitHub API request")
        if not re.fullmatch(r"/(?:issues(?:\?[^ ]{0,128})?|issues/[0-9]+/comments(?:\?[^ ]{0,128})?)", path):
            raise ValueError("Unsupported GitHub API endpoint")
        raw = None if payload is None else json.dumps(payload, separators=(",", ":")).encode()
        headers = {"Authorization": "Bearer " + self.token,
                   "Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "JarvisLocalTestAgent/1",
                   "Cache-Control": "no-store"}
        if raw is not None:
            headers["Content-Type"] = "application/json"
        request = Request(API + path, data=raw, headers=headers, method=method)
        with self.opener.open(request, timeout=15) as response:
            value = response.read(1048577)
            if len(value) > 1048576:
                raise ValueError("Oversized GitHub response")
            return json.loads(value)

    def open_issues(self):
        # Paginated, deliberately bounded queue; one new job per poll.
        issues = []
        for page in range(1, 6):
            batch = self.call("GET", f"/issues?state=open&per_page=100&page={page}")
            if type(batch) is not list:
                raise ValueError("Unexpected GitHub Issues response")
            issues.extend(batch)
            if len(batch) < 100:
                return issues
        raise ValueError("GitHub issue queue exceeds safe page limit")

    def has_result_comment(self, number):
        # Detect a prior completed post after crashes between posting and ledger update.
        for page in range(1, 6):
            batch = self.call("GET", f"/issues/{number}/comments?per_page=100&page={page}")
            if type(batch) is not list:
                raise ValueError("Unexpected GitHub comments response")
            if any(type(c) is dict and type(c.get("body")) is str
                   and c["body"].startswith(RESULT_MARKER) for c in batch):
                return True
            if len(batch) < 100:
                return False
        raise ValueError("GitHub comments exceed safe page limit")

    def post_report(self, number, report):
        # Results are intentionally short, structured numbers and codes only.
        encoded = json.dumps(report, sort_keys=True, indent=2, allow_nan=False)
        if len(encoded) > 12000:
            raise ValueError("Test report exceeded safe output limit")
        body = RESULT_MARKER + "\nJARVIS local test report:\n\n\`\`\`json\n" + encoded + "\n\`\`\`"
        return self.call("POST", f"/issues/{number}/comments", {"body": body})
