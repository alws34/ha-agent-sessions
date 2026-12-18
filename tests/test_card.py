"""The card's markup, run under Node (tests/card_harness.js): untrusted text stays text, nothing is cut off, and every
service call goes to the server it was made for."""
import re

from test_flags import card

EVIL = '<img src=x onerror="alert(1)">'
SERVERS = ("sensor.a_sessions", "sensor.b_sessions")


def server(entry, name, **extra):
    return {"integration": "agent_sessions", "config_entry_id": entry, "server": name, "host": "192.0.2.20",
            "user": "dev", "home": "/home/dev", "online": True, "tools": ["claude"], "default_tool": "claude",
            "running": [], "recent": [], "flags": {"claude": []}, "folders": ["~"], "allowed": {"claude": []},
            **extra}


def test_titles_folders_and_names_are_text_not_markup():
    """Session titles come from the first prompt; folders, server names and errors from servers and settings. None of
    them may become HTML in the card (it renders with innerHTML)."""
    running = [{"id": "1.agent-claude-x", "name": f"agent-{EVIL}", "tool": "claude", "title": EVIL, "status": EVIL,
                "cwd": f"/home/dev/{EVIL}", "started": EVIL, "session_id": "s1"}]
    recent = [{"tool": "claude", "session_id": 's2" onclick="x', "title": EVIL, "cwd": EVIL, "updated": EVIL}]
    states = {SERVERS[0]: {"attributes": server("e1", EVIL, user=EVIL, host=EVIL, running=running, recent=recent)},
              SERVERS[1]: {"attributes": server("e2", EVIL, online=False, error=EVIL)}}
    html = card({"mode": "render", "states": states})[0]["html"]
    assert "<img" not in html and 'onclick="x' not in html and "onerror=" not in html.replace("onerror=&quot;", "")
    assert html.count("&lt;img src=x onerror=&quot;alert(1)&quot;&gt;") >= 6


def test_nothing_is_cut_off():
    """Long titles and server names wrap (rows grow); the server chips wrap instead of scrolling off the edge."""
    style = card({"mode": "render", "states": {SERVERS[0]: {"attributes": server("e1", "A")}}})[0]["style"]
    assert "ellipsis" not in style.replace("with an ellipsis", "")
    assert not re.search(r"overflow(-x)?:\s*(hidden|auto)", style)
    assert re.search(r"\.chips \{[^}]*flex-wrap: wrap", style) and re.search(r"\.row \{[^}]*min-height", style)
    assert not re.search(r"\.row \{[^}]*[^-]height:", style)
    # only the short tool badge keeps to one line
    assert {m.group(1).strip() for m in re.finditer(r"([^{}]+)\{[^}]*white-space: nowrap", style)} == {".tool"}


def test_calls_go_to_the_dialogs_server():
    """A dialog opened for server e2 sends to e2, even if the card's slides changed while it was open."""
    servers = [server("e1", "A"), server("e2", "B")]
    sent = card({"mode": "call", "servers": servers, "sel": "e1", "service": "new_session",
                 "data": {"config_entry_id": "e2", "tool": "claude"}},
                {"mode": "call", "servers": servers, "sel": "e1", "service": "stop_session",
                 "data": {"session": "1.x"}})
    assert sent[0]["data"]["config_entry_id"] == "e2" and sent[1]["data"]["config_entry_id"] == "e1"
