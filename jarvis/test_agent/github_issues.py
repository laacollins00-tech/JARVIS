"""Minimal GitHub Issues API transport; no repository-code write permissions."""
import json
import re

from jarvis.contracts import canonical, strict_json
from jarvis.errors import FoundationError
from .report_contract import validate_report
from urllib.request import (HTTPRedirectHandler, HTTPSHandler, ProxyHandler,
                            Request, build_opener)

REPO = "laacollins00-tech/JARVIS"
API = "https://api.github.com/repos/" + REPO
RESULT_MARKER = "<!-- JARVIS-TEST-AGENT-RESULT-V1 -->"
REPORT_PREFIX = RESULT_MARKER + "\nJARVIS local test report:\n\n```json\n"
REPORT_SUFFIX = "\n```"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("GitHub API redirected unexpectedly")


class GithubIssueClient:
    """Issues read/write only. Token is supplied via process environment."""

    def __init__(self, token, *, opener=None, allow_public_reports=False):
        if not isinstance(token, str) or not 16 <= len(token) <= 512:
            raise ValueError("GitHub Issues token not configured")
        if type(allow_public_reports) is not bool:
            raise ValueError("Invalid public reporting preference")
        self.token = token
        self.allow_public_reports = allow_public_reports
        self._account_id = None
        # Never use system proxy settings to forward the token to a proxy.
        self.opener = opener or build_opener(ProxyHandler({}), NoRedirect(), HTTPSHandler())

    def call(self, method, path, payload=None):
        if method not in ("GET", "POST"):
            raise ValueError("Unsupported GitHub API request")
        if method == "GET" and path == "/user":
            url = "https://api.github.com/user"
        elif method == "GET" and path == "":
            url = API
        elif method == "GET" and re.fullmatch(
                r"/(?:issues\?state=open&per_page=100&page=[1-5]|issues/[1-9][0-9]*/comments\?per_page=100&page=[1-5])", path):
            url = API + path
        elif method == "POST" and re.fullmatch(r"/issues/[1-9][0-9]*/comments", path):
            url = API + path
        else:
            raise ValueError("Unsupported GitHub API endpoint")
        raw = None if payload is None else json.dumps(payload, separators=(",", ":")).encode()
        headers = {"Authorization": "Bearer " + self.token,
                   "Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "JarvisLocalTestAgent/1",
                   "Cache-Control": "no-store"}
        if raw is not None:
            headers["Content-Type"] = "application/json"
        request = Request(url, data=raw, headers=headers, method=method)
        with self.opener.open(request, timeout=15) as response:
            value = response.read(1048577)
            if len(value) > 1048576:
                raise ValueError("Oversized GitHub response")
            return json.loads(value)

    def verify_repository(self):
        repo = self.call("GET", "")
        if (type(repo) is not dict or repo.get("full_name") != REPO
                or type(repo.get("private")) is not bool
                or repo.get("visibility") != ("private" if repo["private"] else "public")):
            raise ValueError("Repository visibility could not be verified")
        if not repo["private"] and not self.allow_public_reports:
            raise ValueError("Public diagnostic reporting disabled by local configuration")

    def account_id(self):
        if self._account_id is None:
            user = self.call("GET", "/user")
            if type(user) is not dict or type(user.get("id")) is not int or user["id"] <= 0:
                raise ValueError("Authenticated result account unavailable")
            self._account_id = user["id"]
        return self._account_id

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

    def has_result_comment(self, number, *, expected=None, request=None):
        """Require the token account and exact report or request identity."""
        if (expected is None) == (request is None):
            raise ValueError("An exact report or request identity is required")
        author_id = self.account_id()
        for page in range(1, 6):
            batch = self.call("GET", f"/issues/{number}/comments?per_page=100&page={page}")
            if type(batch) is not list:
                raise ValueError("Unexpected GitHub comments response")
            for comment in batch:
                if type(comment) is not dict or type(comment.get("user")) is not dict:
                    continue
                user_id = comment["user"].get("id")
                body = comment.get("body")
                if (type(user_id) is not int or user_id != author_id
                        or type(body) is not str or len(body) > 12200
                        or not body.startswith(REPORT_PREFIX) or not body.endswith(REPORT_SUFFIX)):
                    continue
                try:
                    report = strict_json(body[len(REPORT_PREFIX):-len(REPORT_SUFFIX)])
                    validate_report(number, report)
                except (FoundationError, ValueError, TypeError, OverflowError):
                    continue
                if expected is not None and canonical(report) == canonical(expected):
                    return True
                if request is not None and (report.get("nonce") == request.nonce
                        and report.get("test_id") == request.test_id
                        and report["agent_target"] == request.target):
                    return True
            if len(batch) < 100:
                return False
        raise ValueError("GitHub comments exceed safe page limit")

    def post_report(self, number, report):
        # Results are intentionally short, structured numbers and codes only.
        self.verify_repository()
        validate_report(number, report)
        encoded = json.dumps(report, sort_keys=True, indent=2, allow_nan=False)
        if len(encoded) > 12000:
            raise ValueError("Test report exceeded safe output limit")
        body = REPORT_PREFIX + encoded + REPORT_SUFFIX
        return self.call("POST", f"/issues/{number}/comments", {"body": body})
