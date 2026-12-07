"""A single poll covers multiple releases, including an annotated tag and a backport."""
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github"))
from select_release import api_pages, pending, resolve_tags


def release(version, day=20, draft=False, prerelease=False):
    return dict(tag_name="companion-v" + version, published_at=f"2026-11-{day:02}T00:00:00Z",
                draft=draft, prerelease=prerelease)


releases = [release("1.18.0"), release("1.17.0", 1), release("1.17.2"),
            release("1.19.0"), release("1.20.0"), release("2.0.0", draft=True),
            release("2.1.0", prerelease=True), release("2.0.0-rc1"), release("1.19.1")]
tags = pending(releases, "companion-v1.18.0", "2026-11-15T00:00:00Z", {"companion-v1.19.1"})
assert tags == ["companion-v1.17.2", "companion-v1.19.0", "companion-v1.20.0"]
assert pending(releases, "companion-v1.18.0", "2026-11-15T00:00:00Z", set(tags) | {"companion-v1.19.1"}) == []
refs = "\n".join(["a"*40+" refs/tags/"+tags[0], "b"*40+" refs/tags/"+tags[1],
                  "c"*40+" refs/tags/"+tags[1]+"^{}", "d"*40+" refs/tags/"+tags[2]])
assert [r["commit"] for r in resolve_tags(refs, tags)] == [n*40 for n in "acd"]

command = ("gh", "api", "--paginate", "--slurp", "repos/example/repo/releases")
unavailable = subprocess.CompletedProcess(command, 1, "[[]", "gh: Server Error (HTTP 502)")
ok = subprocess.CompletedProcess(command, 0, '[[{"tag_name":"companion-v1.19.0"}]]', "")
for failures, expected_calls in [([unavailable, ok], 2), ([unavailable] * 3, 3),
                                  ([subprocess.CompletedProcess(command, 1, "", "gh: HTTP 403")], 1)]:
    with patch("select_release.subprocess.run", side_effect=failures) as run, \
         patch("select_release.time.sleep") as sleep, patch("select_release.sys.stderr"):
        try:
            assert api_pages(command[-1]) == [{"tag_name": "companion-v1.19.0"}]
        except subprocess.CalledProcessError:
            assert failures[-1] != ok
        else:
            assert failures[-1] == ok
        assert run.call_count == expected_calls
        assert [args[0] for args, _ in sleep.call_args_list] == [1, 2][:expected_calls - 1]
print("Verified release detection, annotated tag resolution, and bounded retries for transient GitHub errors.")
