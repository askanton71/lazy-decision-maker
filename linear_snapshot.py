"""Export a single Linear project for a local LDM review."""

import argparse
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener
from uuid import UUID

from ldm import RejectRedirects


PROJECT = """query ProjectSnapshot($id: String!, $after: String) {
  project(id: $id) {
    id name description content
    issues(first: 25, after: $after) {
      nodes { id identifier title description state { name type } }
      pageInfo { hasNextPage endCursor }
    }
  }
}"""

COMMENTS = """query IssueComments($id: String!, $after: String) {
  issue(id: $id) {
    comments(first: 50, after: $after) {
      nodes { id body createdAt }
      pageInfo { hasNextPage endCursor }
    }
  }
}"""


def query(api_key, document, **variables):
    request = Request(
        "https://api.linear.app/graphql",
        data=json.dumps({"query": document, "variables": variables}).encode(),
        headers={"Authorization": api_key, "Content-Type": "application/json"},
    )
    try:
        with build_opener(RejectRedirects()).open(request, timeout=30) as response:
            result = json.loads(response.read(4_000_000))
    except HTTPError as error:
        raise ValueError(f"Linear returned HTTP {error.code}") from None
    except (URLError, TimeoutError):
        raise ValueError("Could not reach Linear or the request timed out") from None
    if not isinstance(result, dict) or result.get("errors") or not isinstance(result.get("data"), dict):
        raise ValueError("Linear did not return a complete data response")
    return result["data"]


def pages(connection, fetch_next):
    seen = set()
    while True:
        yield from connection["nodes"]
        info = connection["pageInfo"]
        if not info["hasNextPage"]:
            return
        cursor = info["endCursor"]
        if not cursor or cursor in seen:
            raise ValueError("Linear returned an invalid pagination cursor")
        seen.add(cursor)
        connection = fetch_next(cursor)


def snapshot(api_key, project_id):
    def project_page(after):
        project = query(api_key, PROJECT, id=project_id, after=after)["project"]
        if not project or project.get("id") != project_id:
            raise ValueError("The specified Linear project is unavailable")
        return project

    project = project_page(None)
    issues = list(pages(project["issues"], lambda cursor: project_page(cursor)["issues"]))
    for issue in issues:
        def comment_page(after):
            return query(api_key, COMMENTS, id=issue["id"], after=after)["issue"]["comments"]

        issue["comments"] = list(pages(comment_page(None), comment_page))
    return {
        "id": project["id"],
        "name": project["name"],
        "summary": project["description"],
        "overview": project["content"],
        "issues": issues,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True, type=UUID, help="Linear project UUID")
    args = parser.parse_args()
    api_key = os.environ.get("LINEAR_API_KEY")
    if not api_key:
        parser.error("Set LINEAR_API_KEY to a team-scoped, read-only key")
    try:
        result = snapshot(api_key, str(args.project_id))
    except (ValueError, KeyError, TypeError) as error:
        message = str(error) if isinstance(error, ValueError) and not isinstance(error, json.JSONDecodeError) else "Unexpected Linear response"
        parser.exit(1, f"ldm: {message}\n")
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
