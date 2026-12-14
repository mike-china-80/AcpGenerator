"""UTF-8 is the standard at every boundary (`R-OG-30`, `S1-58`), offline.

What is asserted:

* printable text reaches a terminal or a page as itself, and a control, a format
  character (escape, bidirectional override, zero-width joiner) or a line separator
  shows as ``?`` while its neighbours stay unchanged (`R-OG-30.3`);
* a French line with accents, a ligature, a non-Latin word and an emoji is kept as
  it is, and a line feed, a tab and a no-break space survive (`R-OG-30.2`);
* widths are per code point: ``é`` as one code point and as ``e`` plus a combining
  acute measure one column, and eighty such characters are not wrapped (`R-OG-30.4`);
* under a ``cp1252`` stream the standard streams are reconfigured to UTF-8, so the
  same bytes are written (`R-OG-30.1`);
* a static scan of ``orchestration/`` finds no text-mode ``open``, ``read_text`` or
  ``write_text`` without ``encoding``, and no response without the charset; a
  planted violation reddens the scan.
"""

import ast
import io
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import textsafe, views  # noqa: E402

ORCHESTRATION = REPO_ROOT / "orchestration"


def _text_open_findings(source, name="<planted>"):
    """Lines of ``source`` that open text without an encoding, as ``file:line`` strings."""

    findings = []
    tree = ast.parse(source, filename=name)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        keywords = {keyword.arg for keyword in node.keywords}
        function = node.func
        name_of = function.id if isinstance(function, ast.Name) else (
            function.attr if isinstance(function, ast.Attribute) else None
        )
        if name_of == "open" and isinstance(function, ast.Name):
            mode = None
            if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
                mode = node.args[1].value
            for keyword in node.keywords:
                if keyword.arg == "mode" and isinstance(keyword.value, ast.Constant):
                    mode = keyword.value.value
            if mode is None:
                mode = "r"
            if "b" not in str(mode) and "encoding" not in keywords:
                findings.append(f"{name}:{node.lineno} open")
        elif (name_of in ("run", "Popen", "check_output", "check_call")
              and {"text", "universal_newlines"} & keywords and "encoding" not in keywords):
            # `R-OG-44.1`: a child's text pipe is decoded as UTF-8, never as the locale.
            findings.append(f"{name}:{node.lineno} text pipe")
        elif name_of in ("read_text", "write_text") and isinstance(function, ast.Attribute):
            if "encoding" not in keywords and not any(
                isinstance(arg, ast.Constant) and arg.value is None for arg in node.args
            ):
                findings.append(f"{name}:{node.lineno} {name_of}")
    return findings


def _orchestration_sources():
    for path in sorted(ORCHESTRATION.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        yield path


class PrintableTests(unittest.TestCase):
    def test_accents_ligatures_scripts_and_emoji_print_as_themselves(self):
        line = "Été, le ﬁ ligature, Пример, 漢字, 😀 et l'espace fine"
        self.assertEqual(textsafe.printable(line), line)

    def test_line_feed_and_tab_are_kept(self):
        self.assertEqual(textsafe.printable("a\tb\nc"), "a\tb\nc")

    def test_escape_rlo_and_zero_width_joiner_show_as_question_marks(self):
        line = "ok \x1b[31m red ‮ rtl ‍ joined ⁦ iso   sep \u009b c1 done"
        shown = textsafe.printable(line)
        self.assertEqual(shown.count("?"), 6, shown)
        self.assertNotIn("\x1b", shown)
        self.assertNotIn("‮", shown)
        self.assertNotIn("‍", shown)
        self.assertIn("ok ", shown)
        self.assertTrue(shown.endswith(" done"), shown)

    def test_a_planted_pass_through_would_redden_the_rule(self):
        """The paired control: the identity function keeps the escape and so fails."""

        planted = "\x1b[31m"
        self.assertNotEqual(textsafe.printable(planted), planted)

    def test_the_questions_block_uses_the_same_rule(self):
        self.assertEqual(views._printable("Quel modèle ?‮"), "Quel modèle ??")


class WidthTests(unittest.TestCase):
    def test_composed_and_decomposed_e_acute_measure_one_column(self):
        self.assertEqual(textsafe.display_columns("é"), 1)
        self.assertEqual(textsafe.display_columns("é"), 1)

    def test_eighty_such_characters_are_not_wrapped(self):
        line = "é" * 80
        self.assertEqual(textsafe.display_columns(line), 80)
        self.assertEqual(views.display_columns(line), 80)


class StreamTests(unittest.TestCase):
    def test_a_cp1252_stream_writes_the_utf8_bytes_after_the_declaration(self):
        raw = io.BytesIO()
        stream = io.TextIOWrapper(raw, encoding="cp1252", newline="\n")
        textsafe.use_utf8_streams([stream])
        self.assertEqual(stream.encoding.lower().replace("-", ""), "utf8")
        stream.write("Été ﬁ 漢 😀\n")
        stream.flush()
        self.assertEqual(raw.getvalue(), "Été ﬁ 漢 😀\n".encode("utf-8"))

    def test_a_stream_without_reconfigure_is_left_alone(self):
        buffer = io.StringIO()
        textsafe.use_utf8_streams([buffer])
        buffer.write("é")
        self.assertEqual(buffer.getvalue(), "é")


class StaticScanTests(unittest.TestCase):
    def test_no_text_open_or_read_write_lacks_an_encoding(self):
        findings = []
        for path in _orchestration_sources():
            source = path.read_text(encoding="utf-8")
            findings.extend(_text_open_findings(source, path.relative_to(REPO_ROOT).as_posix()))
        self.assertEqual(findings, [], "every text open declares its encoding")

    def test_a_planted_text_open_reddens_the_scan(self):
        planted = "def f(p):\n    return open(p).read()\n"
        self.assertEqual(_text_open_findings(planted), ["<planted>:2 open"])
        planted_path = "def f(p):\n    return p.read_text()\n"
        self.assertEqual(_text_open_findings(planted_path), ["<planted>:2 read_text"])

    def test_a_planted_text_pipe_without_encoding_reddens_the_scan(self):
        planted = "import subprocess\nsubprocess.run(['x'], capture_output=True, text=True)\n"
        self.assertEqual(_text_open_findings(planted), ["<planted>:2 text pipe"])

    def test_a_binary_open_and_an_encoded_open_pass(self):
        clean = (
            "def f(p):\n    open(p, 'rb').read()\n    open(p, encoding='utf-8').read()\n"
            "    p.read_text(encoding='utf-8')\n"
        )
        self.assertEqual(_text_open_findings(clean), [])

    def test_every_response_content_type_declares_the_utf8_charset(self):
        from orchestration.web import server

        for name in ("HTML_TYPE", "CSS_TYPE", "JSON_TYPE", "JS_TYPE"):
            with self.subTest(constant=name):
                self.assertIn("charset=utf-8", getattr(server, name))

    def test_no_function_named_for_folding_remains(self):
        names = []
        for path in _orchestration_sources():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and "fold" in node.name.lower():
                    names.append(f"{path.name}:{node.name}")
        self.assertEqual(names, [])


if __name__ == "__main__":
    unittest.main()
