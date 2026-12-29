"""Make timed WebVTT dialogue from an ordered script and an optional translation."""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import textwrap
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def milliseconds(seconds):
    try:
        value = Decimal(str(seconds))
    except InvalidOperation as exc:
        raise ValueError("Expected a time in seconds") from exc
    if not value.is_finite() or value < 0:
        raise ValueError("Time must be finite and non-negative")
    return int((value * 1000).to_integral_value(rounding=ROUND_HALF_UP))


def timestamp(ms):
    hours, rest = divmod(ms, 3600000)
    minutes, rest = divmod(rest, 60000)
    seconds, millis = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02}.{millis:03}"


def render_vtt(lines, duration, translations=None):
    """Align by cue ID, reject overlaps after rounding, and preserve manual line breaks."""
    limit = milliseconds(duration)
    if not isinstance(lines, list) or not lines or limit <= 0:
        raise ValueError("Provide a nonempty script and a positive duration")
    if translations is not None and not isinstance(translations, dict):
        raise ValueError("Translations must map cue IDs to text")
    end_previous = 0
    seen = set()
    blocks = ["WEBVTT"]
    for line in lines:
        if not isinstance(line, dict):
            raise ValueError("Each dialogue entry must be an object")
        name = line.get("id")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name in seen:
            raise ValueError("Use unique cue IDs with letters, digits, hyphens or underscores")
        seen.add(name)
        start, end = milliseconds(line.get("start")), milliseconds(line.get("end"))
        if not end_previous <= start < end <= limit:
            raise ValueError(f"Invalid interval for cue {name}")
        end_previous = end
        text = line.get("text") if translations is None else translations.get(name)
        if not isinstance(text, str) or not text.strip() or "\x00" in text:
            raise ValueError(f"Missing or invalid caption for cue {name}")
        rows = text.strip().splitlines()
        if any(not row.strip() for row in rows):
            raise ValueError(f"Blank line inside cue {name}")
        if len(rows) == 1 and " " in text and len(rows[0]) > 46:
            # Prefer two balanced lines, keeping a clause together when possible.
            words = rows[0].split()
            splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
            choices = [(a, b) for a, b in splits if max(len(a), len(b)) <= 52]
            if choices:
                rows = min(choices, key=lambda pair: abs(len(pair[0]) - len(pair[1]))
                           - 14 * int(pair[0].endswith((".", ",", "!", "?"))))
            else:
                rows = textwrap.wrap(rows[0], width=46, break_long_words=False, break_on_hyphens=False)
        payload = "\n".join(html.escape(row.strip(), quote=False) for row in rows)
        blocks.append(f"{name}\n{timestamp(start)} --> {timestamp(end)}\n{payload}")
    if translations is not None and set(translations) != seen:
        raise ValueError("Translation contains unknown cue IDs")
    return "\n\n".join(blocks) + "\n"


def export_vtt(script, duration, output, translation=None):
    def read(file):
        return json.loads(Path(file).read_text(encoding="utf-8"))

    lines = read(script)
    content = render_vtt(lines, duration, read(translation) if translation else None)
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)
    return {"file": str(target), "cues": len(lines), "duration_ms": milliseconds(duration)}
