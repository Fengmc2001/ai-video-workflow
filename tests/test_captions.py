from pathlib import Path
import json
import tempfile
import unittest

from aivideo_workflow.captions import export_vtt, milliseconds, render_vtt, timestamp


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "traffic-safety"


def cue(key="A", start=0, end=1, text="Hello"):
    return {"id": key, "text": text, "start": start, "end": end}


class CaptionTests(unittest.TestCase):
    def test_gallery_tracks_match_the_released_script(self):
        film = json.loads((EXAMPLE / "english-version.json").read_text(encoding="utf-8"))
        script = json.loads((EXAMPLE / "dialogue.en.json").read_text(encoding="utf-8"))
        ja = json.loads((EXAMPLE / "subtitles.ja.json").read_text(encoding="utf-8"))
        self.assertEqual(script, film["script"])
        for language, mapping in (("en", None), ("ja", ja)):
            track = render_vtt(script, film["duration_seconds"], mapping)
            self.assertEqual(track.count(" --> "), 8)
            self.assertEqual(track, (ROOT / "site" / (language + ".vtt")).read_text(encoding="utf-8"))

    def test_rounding_across_minute_and_hour_boundaries(self):
        self.assertEqual(timestamp(milliseconds("59.9995")), "00:01:00.000")
        self.assertEqual(timestamp(milliseconds(3601.25)), "01:00:01.250")
        for value in (float("inf"), float("nan"), -0.1, None):
            with self.assertRaises(ValueError):
                milliseconds(value)

    def test_invalid_intervals_and_duplicate_ids(self):
        for lines in ([], [cue(end=0.0004)], [cue(end=2.001)], [cue(), cue("B", .9, 1.4)],
                      [cue(), cue("A", 1.0, 1.4)], [cue("not valid")]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                render_vtt(lines, 2)

    def test_translation_errors(self):
        for translation in ({"B": "Hi"}, {"A": "Hi", "B": "Bye"}, {"A": " "}, {"A": "a\n\nb"}):
            with self.subTest(translation=translation), self.assertRaises(ValueError):
                render_vtt([cue()], 2, translation)

    def test_plain_text_and_adjacent_lines(self):
        data = render_vtt([cue(text="A & B\n<ok>"), cue("B", 1, 2)], 2)
        self.assertIn("A &amp; B\n&lt;ok&gt;", data)
        self.assertEqual(data.count(" --> "), 2)

    def test_output_never_replaces_an_existing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "sample.vtt"
            script = EXAMPLE / "dialogue.en.json"
            self.assertEqual(export_vtt(script, 53, out)["cues"], 8)
            with self.assertRaises(FileExistsError):
                export_vtt(script, 53, out)


if __name__ == "__main__":
    unittest.main()
