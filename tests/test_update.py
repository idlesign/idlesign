import pytest

from scripts.update import END, START, render_table, update_profile

def make_release(day):
    return {
        "project": f"app{day}", "repository": f"owner/app{day}", "tag": "v1",
        "url": f"https://github.com/owner/app{day}/releases/tag/v1", "published": f"2026-12-{day:02d}T01:00:00Z",
    }

def test_update_changes_only_block(tmp_path):
    path = tmp_path / "README.md"
    path.write_text(f"Intro\n{START}\nold\n{END}\nFooter\n", encoding="utf-8")
    feed = [make_release(day) for day in range(1, 7)]
    feed.append({**make_release(7), "project": "app6"})

    update_profile(path, feed)
    updated = path.read_text(encoding="utf-8")
    update_profile(path, feed)

    assert path.read_text(encoding="utf-8") == updated
    assert updated.startswith(f"Intro\n{START}\n")
    assert updated.endswith(f"\n{END}\nFooter\n")
    assert "[app7 v1]" in updated
    assert updated.count("#project=app6") == 1
    assert updated.index("#project=app6") < updated.index("#project=app5")
    assert updated.count("#project=") == 5
    assert "app1" not in updated

@pytest.mark.parametrize("text", [START, END + START, START + START + END])
def test_invalid_markers(tmp_path, text):
    path = tmp_path / "README.md"
    path.write_text(text, encoding="utf-8")

    with pytest.raises(ValueError, match="markers"):
        update_profile(path, [make_release(1)])

    assert path.read_text(encoding="utf-8") == text

@pytest.mark.parametrize("feed", [
    [], [{**make_release(1), "url": "https://example.com"}],
    [{**make_release(1), "project": "bad|link"}], [{**make_release(1), "tag": "v1](other)"}],
])
def test_invalid_feed(feed):

    with pytest.raises(ValueError, match="Invalid|empty"):
        render_table(feed)
