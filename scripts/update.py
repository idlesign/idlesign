"""Update only the release block in the profile from the public Pages feed."""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, unquote

START = "<!-- releases:start -->"
END = "<!-- releases:end -->"
PROFILE = Path(__file__).resolve().parents[1] / "README.md"

def render_table(feed: list[dict]) -> str:
    """Format the five newest projects. Reject incomplete or unsafe input before writing."""

    if not isinstance(feed, list) or not feed:
        raise ValueError("Missing or empty release feed")

    rows = ["| Project | Release | Published (UTC) |", "| --- | --- | --- |"]
    seen = set()

    for item in sorted(feed, key=lambda entry: entry["published"], reverse=True):
        project, repository, tag = item["project"], item["repository"], item["tag"]
        published = item["published"]

        if not re.fullmatch(r"[a-zA-Z0-9_-]+", project) or not re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", repository):
            raise ValueError("Invalid project or repository")

        base = f"https://github.com/{repository}/releases/tag/"
        url = item["url"]

        if not re.fullmatch(r"[a-zA-Z0-9._+/-]+", tag) or not url.startswith(base) or unquote(url[len(base):]) != tag:
            raise ValueError(f"Invalid release link for {project}")

        if not published.endswith("Z"):
            raise ValueError("Missing UTC timestamp")

        date = datetime.fromisoformat(published).date()

        if project in seen:
            continue

        seen.add(project)
        component = repository.split("/")[1]
        version = tag if project == component else f"{component} {tag}"
        target = f"https://idlesign.github.io/#project={project}"
        rows.append(f"| [{project}]({target}) | [{version}]({base}{quote(tag)}) | {date} |")

        if len(seen) == 5:
            break

    return "\n".join(rows)

def update_profile(path: Path, feed: list[dict]) -> None:
    """Preserve all manual content, including whitespace outside the markers."""
    current = path.read_bytes().decode("utf-8")

    if current.count(START) != 1 or current.count(END) != 1 or current.index(START) >= current.index(END):
        raise ValueError("Expected one ordered pair of release markers")

    prefix = current[:current.index(START) + len(START)]
    suffix = current[current.index(END):]
    updated = f"{prefix}\n{render_table(feed)}\n{suffix}"

    if updated != current:
        path.write_bytes(updated.encode("utf-8"))

if __name__ == "__main__":
    update_profile(PROFILE, json.load(sys.stdin))
