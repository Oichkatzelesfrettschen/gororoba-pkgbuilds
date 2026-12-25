#!/usr/bin/env python3
"""Check that the lines a change adds use American spelling and hold no new emoji.

Usage: python3 -I ci/check_us_spelling.py BASE [HEAD]     (from inside the repository to check)
       python3 -I ci/check_us_spelling.py --self-test

A British variant is a word that typos rejects under --locale en-us and accepts under its default locale, so an
ordinary typo is no finding here. The check reads the lines git diff BASE...HEAD adds and removes in prose and source
files. A word the change removes as often as it adds is carried text, and lines the change leaves alone are never read.
Three kinds of added text pass: Markdown code (a span or a fenced block), an identifier that the same source file
already holds outside its line comments at the merge base, and what ci/us_spelling_allow.txt lists. Data files (TSV,
JSON, CSV, BibTeX) and .txt files are out of scope, since they quote upstream titles and hold captured output.

The emoji pass reads the added lines of every file git diffs as text, data files and code spans included. It reports a
character with default emoji presentation, a pictograph from U+1F000 to U+1FAFF, and a symbol that U+FE0F or U+20E3
forces to emoji form. Greek letters, mathematical operators, arrows, box drawing and text-default symbols below U+1F000
such as U+2714 pass. An emoji the change removes from an unlisted file as often as it adds it is carried text. A file
git calls binary, by content or attribute, is not read.

An allow-list line is "path GLOB" (files the spelling pass leaves unread), "text PHRASE" (a quoted title, a name, an
upstream identifier, matched as whole words) or "emoji GLOB" (files whose emoji are upstream text or captured output);
"#" starts a comment line.

Exit: 0 clean, 1 a British variant or an emoji is added, 2 usage, git or tool failure.
"""

from __future__ import annotations

import ast
import json
import re
import subprocess  # noqa: S404 - git and typos are the only commands, called without a shell
import sys
import tempfile
from collections import Counter
from fnmatch import fnmatchcase
from pathlib import Path
from typing import NamedTuple

TYPOS_MINIMUM = (1, 44, 0)
ALLOW_LIST = "ci/us_spelling_allow.txt"
MARKDOWN = (".md",)
PROSE = (*MARKDOWN, ".tex", ".rst")
SOURCE = (".py", ".sh", ".rs", ".lean", ".v", ".c", ".h", ".cpp", ".hpp", ".toml", ".yml", ".yaml")
CODE_SPAN = re.compile("(`+)(?!`).+?(?<!`)\\1(?!`)")
FENCE = re.compile(r" *(`{3,}|~{3,})(.*)")
COMMENTS = {
    (".py", ".sh", ".toml", ".yml", ".yaml"): "#",
    (".rs", ".c", ".h", ".cpp", ".hpp"): r"//|/\*",
    (".lean",): "--|/-",
    (".v",): r"\(\*",
}
# Unicode 16 Emoji_Presentation and Extended_Pictographic from U+1F000 to U+1FAFF, without the arrows of U+1F800 to
# U+1F8FF, as code point ranges.
EMOJI_RANGES = """
231A-231B 23E9-23EC 23F0 23F3 25FD-25FE 2614-2615 2648-2653 267F 2693 26A1 26AA-26AB 26BD-26BE 26C4-26C5 26CE 26D4
26EA 26F2-26F3 26F5 26FA 26FD 2705 270A-270B 2728 274C 274E 2753-2755 2757 2795-2797 27B0 27BF 2B1B-2B1C 2B50 2B55
1F000-1F0FF 1F10D-1F10F 1F12F 1F16C-1F171 1F17E-1F17F 1F18E 1F191-1F19A 1F1AD-1F1FF 1F201-1F20F 1F21A 1F22F 1F232-1F23A
1F23C-1F23F 1F249-1F53D 1F546-1F64F 1F680-1F6FF 1F774-1F77F 1F7D5-1F7FF 1F90C-1F93A 1F93C-1F945 1F947-1FAFF
"""
EMOJI = re.compile(
    ".?[\\ufe0f\\u20e3]+|["
    + "".join("-".join(chr(int(end, 16)) for end in span.split("-")) for span in EMOJI_RANGES.split())
    + "]"
)
HUNK = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


class CheckError(Exception):
    """A failure of git, typos or the allow list, which is no verdict on the change."""


class Line(NamedTuple):
    path: str
    old_path: str
    number: int
    text: str


class Hit(NamedTuple):
    line: Line
    word: str
    fix: str
    offset: int


def run(command: list[str], root: Path, text: str | None = None, ok: tuple[int, ...] = (0,)) -> str:
    try:
        done = subprocess.run(  # noqa: S603 - fixed programs, no shell
            command, cwd=root, input=None if text is None else text.encode(), capture_output=True, check=False
        )
    except OSError as error:
        raise CheckError(f"{command[0]}: {error}") from error
    if done.returncode not in ok:
        raise CheckError(f"{' '.join(command[:4])}: exit {done.returncode}: {done.stderr.decode(errors='replace')}")
    return done.stdout.decode(errors="replace")


def read_allow_list(root: Path) -> tuple[list[str], list[str], list[str]]:
    file = root / ALLOW_LIST
    entries: dict[str, list[str]] = {"path": [], "text": [], "emoji": []}
    for number, raw in enumerate(file.read_text(encoding="utf-8").split("\n") if file.is_file() else [], 1):
        entry = raw.strip()
        if not entry or entry.startswith("#"):
            continue
        kind, _, value = entry.partition(" ")
        if kind not in entries or not value.strip():
            raise CheckError(f'{ALLOW_LIST}:{number}: a line reads "path GLOB", "text PHRASE" or "emoji GLOB"')
        entries[kind].append(value.strip())
    return entries["path"], sorted(entries["text"], key=len, reverse=True), entries["emoji"]


def diff_path(text: str, prefix: str) -> str:
    """The path of a "---" or "+++" header; git quotes a path that holds a quote, a backslash or a control character."""
    path = text[4:].rstrip("\t")
    return (str(ast.literal_eval(path)) if path.startswith('"') else path).removeprefix(prefix)


def changed_lines(root: Path, base: str, head: str, emoji: bool = False) -> tuple[list[Line], list[Line]]:
    """The added and removed lines of base...head, read by the line counts each hunk header states.

    For the emoji pass a renamed file is read whole on both sides, so an emoji that leaves a listed file by a rename is
    new text, and ASCII lines are left out.
    """
    diff = run(
        ["git", "-c", "core.quotepath=off", "diff", "--unified=0", "--inter-hunk-context=0", "--no-color",
         "--no-ext-diff", "--no-textconv",
         "--no-renames" if emoji else "--find-renames", "--src-prefix=a/", "--dst-prefix=b/", f"{base}...{head}", "--"],
        root,
    )  # fmt: skip
    added: list[Line] = []
    removed: list[Line] = []
    old = new = ""
    old_left = new_left = old_at = new_at = 0
    for text in diff.split("\n"):
        if old_left and text.startswith("-"):
            if not (emoji and text.isascii()):
                removed.append(Line(old, old, old_at, text[1:]))
            old_left, old_at = old_left - 1, old_at + 1
        elif new_left and text.startswith("+"):
            if not (emoji and text.isascii()):
                added.append(Line(new, old, new_at, text[1:]))
            new_left, new_at = new_left - 1, new_at + 1
        elif text.startswith("--- "):
            old = diff_path(text, "a/")
        elif text.startswith("+++ "):
            new = diff_path(text, "b/")
        elif match := HUNK.match(text):
            old_at, new_at = int(match[1]), int(match[3])
            old_left, new_left = int(match[2] or 1), int(match[4] or 1)
    return added, removed


def blank(match: re.Match[str]) -> str:
    return " " * len(match[0])


def typos(root: Path, text: str, *options: str) -> dict[tuple[int, int, str], str]:
    out = run(["typos", "--isolated", "--format", "json", *options, "-"], root, text, ok=(0, 2))
    found: dict[tuple[int, int, str], str] = {}
    for row in out.splitlines():
        try:
            item = json.loads(row)
        except json.JSONDecodeError as error:
            raise CheckError(f"typos printed no JSON: {row[:80]}") from error
        if item.get("type") == "typo":
            found[item["line_num"], item["byte_offset"], item["typo"]] = " or ".join(item["corrections"])
        elif item.get("type") == "error":
            raise CheckError(f"typos: {item.get('message')}")
    return found


def fenced_lines(text: str) -> set[int]:
    """The line numbers of a Markdown file inside fenced code blocks, fences included."""
    inside: set[int] = set()
    fence = ""
    for number, line in enumerate(text.split("\n"), 1):
        match = FENCE.fullmatch(line.rstrip("\r"))
        if fence:
            inside.add(number)
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match and not (match[1][0] == "`" and "`" in match[2]):
            inside.add(number)
            fence = match[1]
    return inside


def british(root: Path, revision: str, lines: list[Line], globs: list[str], phrases: list[str]) -> list[Hit]:
    """The British variants on lines of the files at revision."""
    kept: list[Line] = []
    texts: list[str] = []
    for line in lines:
        if not line.path.endswith(PROSE + SOURCE) or any(fnmatchcase(line.path, glob) for glob in globs):
            continue
        text = line.text.replace("\r", " ")
        for phrase in phrases:
            text = re.sub(rf"(?<!\w){re.escape(phrase)}(?!\w)", blank, text)
        if line.path.endswith(MARKDOWN):
            text = CODE_SPAN.sub(blank, text)
        kept.append(line)
        texts.append(text)
    if not kept:
        return []
    joined = "\n".join(texts) + "\n"
    american = typos(root, joined, "--locale", "en-us")
    either = typos(root, joined)
    hits = [
        Hit(kept[number - 1], word, fix, len(texts[number - 1].encode()[:offset].decode(errors="replace")))
        for (number, offset, word), fix in sorted(american.items())
        if (number, offset, word) not in either
    ]
    code = {
        path: fenced_lines(run(["git", "show", f"{revision}:{path}"], root))
        for path in {hit.line.path for hit in hits if hit.line.path.endswith(MARKDOWN)}
    }
    return [hit for hit in hits if hit.line.number not in code.get(hit.line.path, ())]


def code_part(path: str, text: str) -> str:
    """A source line up to its line comment. A marker inside a string cuts early, which only narrows the exemption."""
    marker = next(marker for suffixes, marker in COMMENTS.items() if path.endswith(suffixes))
    return re.split(marker, text, maxsplit=1)[0]


def identifier(hit: Hit) -> str:
    """The whole identifier around a hit, such as neighbour_ok around neighbour."""
    text = hit.line.text
    start, end = hit.offset, hit.offset + len(hit.word)
    while start and (text[start - 1].isalnum() or text[start - 1] == "_"):
        start -= 1
    while end < len(text) and (text[end].isalnum() or text[end] == "_"):
        end += 1
    return text[start:end]


def findings(root: Path, base: str, head: str) -> list[Hit]:
    globs, phrases, _ = read_allow_list(root)
    added, removed = changed_lines(root, base, head)
    fork = run(["git", "merge-base", base, head], root).strip()
    carried = Counter(hit.word.lower() for hit in british(root, fork, removed, globs, phrases))
    before: dict[str, set[str]] = {}
    new: list[Hit] = []
    for hit in british(root, head, added, globs, phrases):
        path = hit.line.old_path
        if path.endswith(SOURCE) and hit.line.path.endswith(SOURCE):
            if path not in before:
                old = run(["git", "show", f"{fork}:{path}"], root).split("\n")
                before[path] = {word for text in old for word in re.findall(r"\w+", code_part(path, text))}
            if hit.offset < len(code_part(hit.line.path, hit.line.text)) and identifier(hit) in before[path]:
                continue
        if carried[hit.word.lower()] > 0:
            carried[hit.word.lower()] -= 1
            continue
        new.append(hit)
    return new


def new_emoji(root: Path, base: str, head: str) -> list[tuple[Line, str]]:
    """The emoji base...head adds beyond those it removes, each with its line; listed files count on neither side."""
    globs = read_allow_list(root)[2]
    added, removed = (
        [line for line in side if not any(fnmatchcase(line.path, glob) for glob in globs)]
        for side in changed_lines(root, base, head, emoji=True)
    )
    carried = Counter(mark for line in removed for mark in EMOJI.findall(line.text))
    new: list[tuple[Line, str]] = []
    for line in added:
        for mark in EMOJI.findall(line.text):
            if carried[mark] > 0:
                carried[mark] -= 1
            else:
                new.append((line, " ".join(f"U+{ord(character):04X}" for character in mark)))
    return new


def require_typos(root: Path) -> None:
    """A release changes the dictionaries, so --self-test calibrates the installed version before a verdict counts."""
    stated = run(["typos", "--version"], root).strip()
    match = re.fullmatch(r"typos-cli ([0-9]+)\.([0-9]+)\.([0-9]+)", stated)
    if match is None or tuple(map(int, match.groups())) < TYPOS_MINIMUM:
        minimum = ".".join(map(str, TYPOS_MINIMUM))
        raise CheckError(f"typos on PATH states {stated!r}; the check needs typos {minimum} or later (pip: typos)")


def self_test() -> int:
    """Known-bad and known-good changes in a scratch repository; each case states the words it must report."""
    start = {
        "a.md": "The centre is old text.\nA plain line.\n",
        "a.py": "# The old behaviour.\ncentre = 1\n\n\ndef neighbour_ok():\n    return centre\n",
        "t.tsv": "x\ty\n",
        "e.md": "Done \U0001f600.\nA plain line.\n",
        "h.md": "\u2714\ufe0f\n",
        "raw/k.txt": "a \u26a1\nb\nc\n",
        ALLOW_LIST: "# names\ntext Centre National\ntext normalise\npath quoted/*\nemoji raw/*\n",
    }
    fence = "```"
    cases: list[tuple[str, dict[str, str | None], list[str]]] = [
        ("a new British word in prose", {"a.md": start["a.md"] + "The colour is new.\n"}, ["colour"]),
        ("a new American word", {"a.md": start["a.md"] + "The color is new.\n"}, []),
        ("an ordinary typo", {"a.md": start["a.md"] + "We recieve teh data.\n"}, []),
        ("an edited line that carries the word", {"a.md": "The centre is old text, edited.\nA plain line.\n"}, []),
        ("a second use beside a carried one", {"a.md": "The centre is a centre.\nA plain line.\n"}, ["centre"]),
        ("a moved line", {"a.md": "A plain line.\n", "b.md": "The centre is old text.\n"}, []),
        ("a Markdown code span", {"a.md": start["a.md"] + "Call `neighbour_ok` first.\n"}, []),
        ("prose beside a code span", {"a.md": start["a.md"] + "The `x` neighbour.\n"}, ["neighbour"]),
        ("a listed name", {"a.md": start["a.md"] + "Centre National de la Recherche Scientifique.\n"}, []),
        ("a listed path", {"quoted/r.md": "The behaviour.\n"}, []),
        ("a data file and a captured log", {"t.tsv": "x\tcolour\n", "log.txt": "colour\n"}, []),
        ("an existing identifier", {"a.py": start["a.py"] + "\n\nprint(neighbour_ok(), centre)\n"}, []),
        ("a new identifier", {"a.py": start["a.py"] + "\n\nbehaviour = 2\n"}, ["behaviour"]),
        ("a new source file", {"n.py": "centre = 1\n"}, ["centre"]),
        ("a diff-like added line", {"a.md": start["a.md"] + "++ b/x colour\n-- a/x\n"}, ["colour"]),
        ("accents before the word", {"a.md": start["a.md"] + "Viénot’s – λ colour.\n"}, ["colour"]),
        ("a path with a space", {"a b.md": "The colour.\n"}, ["colour"]),
        ("a path git quotes", {'q"é.md': "The colour.\n"}, ["colour"]),
        ("a carried word in another case", {"a.md": "Centre is old text.\nA plain line.\n"}, []),
        ("a renamed file", {"a.md": None, "c.md": start["a.md"]}, []),
        ("a renamed source file", {"a.py": None, "m.py": start["a.py"] + "print(centre)\n"}, []),
        ("a file without a final newline", {"a.md": start["a.md"] + "The colour."}, ["colour"]),
        ("a CRLF line", {"a.md": start["a.md"] + "The colour.\r\n"}, ["colour"]),
        ("a fenced block", {"a.md": start["a.md"] + f"{fence}py\ncentre_kernel()\n{fence}\n"}, []),
        ("prose after a fenced block", {"a.md": start["a.md"] + f"{fence}\nx\n{fence}\nThe colour.\n"}, ["colour"]),
        ("a comment beside an identifier", {"a.py": start["a.py"] + "# The centre moves.\n"}, ["centre"]),
        ("a longer word than the listed one", {"a.md": start["a.md"] + "It is normalised.\n"}, ["normalised"]),
        ("a new emoji", {"a.md": start["a.md"] + "Go \U0001f680.\n"}, ["U+1F680"]),
        ("an emoji in a code span", {"a.md": start["a.md"] + "`\u2705`\n"}, ["U+2705"]),
        ("an emoji in data and a log", {"t.tsv": "x\t\u2b50\n", "log.txt": "\u274c\n"}, ["U+274C", "U+2B50"]),
        ("a symbol forced to emoji form", {"a.md": start["a.md"] + "Yes \u2714\ufe0f.\n"}, ["U+2714 U+FE0F"]),
        ("a keycap", {"a.md": start["a.md"] + "Step 1\ufe0f\u20e3\n"}, ["U+0031 U+FE0F U+20E3"]),
        ("another symbol forced to emoji form", {"h.md": "\u2764\ufe0f\n"}, ["U+2764 U+FE0F"]),
        ("an emoji moved out of a listed file", {"raw/k.txt": "x\n", "a.md": start["a.md"] + "\u26a1\n"}, ["U+26A1"]),
        ("two edits beside one line, then a file", {"raw/k.txt": "1\nb\n3\n", "z.md": "\u2705\n"}, ["U+2705"]),
        ("text symbols", {"a.md": start["a.md"] + "\u2714 \u2194 \u03bb \u2208 \u2502 \u2605 \U0001f8b2\n"}, []),
        ("an edited line that carries the emoji", {"e.md": "Done now \U0001f600.\nA plain line.\n"}, []),
        ("a second emoji beside a carried one", {"e.md": "Done \U0001f600\U0001f600.\nA plain line.\n"}, ["U+1F600"]),
        ("another emoji for a removed one", {"e.md": "Done \U0001f389.\nA plain line.\n"}, ["U+1F389"]),
        ("a moved emoji", {"e.md": "A plain line.\n", "f.md": "Done \U0001f600.\n"}, []),
        ("a file with an emoji renamed", {"e.md": None, "g.md": start["e.md"] + "One more.\n"}, []),
        ("a listed file renamed into prose", {"raw/k.txt": None, "k.md": start["raw/k.txt"]}, ["U+26A1"]),
        ("a file with an emoji renamed into a listed path", {"e.md": None, "raw/e.txt": start["e.md"]}, []),
        ("an emoji in a listed file", {"raw/server.txt": "Ready \U0001f680\n"}, []),
        ("an emoji where the spelling pass skips", {"quoted/r.md": "\U0001f680\n"}, ["U+1F680"]),
    ]
    failed = 0
    for name, files, want in cases:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
            run([*git, "init", "-q", "-b", "main"], root)
            # A user's setting that merges hunks and counts the lines between them.
            run([*git, "config", "diff.interHunkContext", "5"], root)
            before: dict[str, str | None] = {**start}
            for change, message in ((before, "start"), (files, "change")):
                for path, text in change.items():
                    if text is None:
                        (root / path).unlink()
                        continue
                    (root / path).parent.mkdir(parents=True, exist_ok=True)
                    (root / path).write_bytes(text.encode())
                run([*git, "add", "-A"], root)
                run([*git, "commit", "-q", "--no-verify", "-m", message], root)
            got = [hit.word for hit in findings(root, "HEAD~1", "HEAD")]
            got += [code for _, code in new_emoji(root, "HEAD~1", "HEAD")]
        if got != want:
            failed += 1
            print(f"self-test: {name}: reported {got}, expected {want}", file=sys.stderr)
    print(f"check_us_spelling: self-test {len(cases) - failed} of {len(cases)} cases pass")
    return 1 if failed else 0


def main(arguments: list[str]) -> int:
    if len(arguments) not in (1, 2) or (arguments[0].startswith("-") and arguments != ["--self-test"]):
        print((__doc__ or "").split("\n\n")[1], file=sys.stderr)
        return 2
    try:
        root = Path(run(["git", "rev-parse", "--show-toplevel"], Path.cwd()).rstrip("\n"))
        require_typos(root)
        if arguments == ["--self-test"]:
            return self_test()
        head = arguments[1] if len(arguments) == 2 else "HEAD"
        new = findings(root, arguments[0], head)
        emoji = new_emoji(root, arguments[0], head)
    except CheckError as error:
        print(f"check_us_spelling: {error}", file=sys.stderr)
        return 2
    for hit in new:
        print(f"{hit.line.path}:{hit.line.number}: {hit.word}: write {hit.fix}")
    if new:
        print(f"check_us_spelling: {len(new)} British variants added; respell them, or list a quoted title, a name or")
        print(f"an upstream identifier in {ALLOW_LIST}")
    for line, code in emoji:
        print(f"{line.path}:{line.number}: {code}: write a word or a plain symbol")
    if emoji:
        print(f"check_us_spelling: {len(emoji)} emoji added; replace them, or list a file of upstream text or captured")
        print(f'output as "emoji GLOB" in {ALLOW_LIST}')
    if new or emoji:
        return 1
    print("check_us_spelling: the added lines use American spelling and add no emoji")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
