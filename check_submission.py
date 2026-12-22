#!/usr/bin/env python3
"""Check that a disinformation shared-task submission ZIP conforms to SUBMISSION_README.md.

Usage:
    python check_submission.py TEAM_submission.zip [--test-dir DIR]

No test data is needed: IDs are checked against the ranges given in SUBMISSION_README.md.
If the official test files are available (--test-dir), their ID column is used instead.

Exit code: 0 = no errors, 1 = errors found (submission would NOT be evaluated),
2 = the file could not be checked at all. Warnings never change the exit code.
Only the Python standard library is required.
"""
import argparse
import csv
import glob
import os
import re
import sys
import zipfile
from collections import defaultdict

LANGS = {"EN": "english", "PL": "polish", "RU": "russian", "SK": "slovak"}
ID_COUNTS = {"EN": 400, "PL": 300, "RU": 200, "SK": 200}
MAX_RUNS = 5
HEADER = ["slavicnlp_id", "disinformation_flag"]
ZIP_RE = re.compile(r"^(?P<team>.+)_submission\.zip$")
PRED_RE = re.compile(r"^(?P<lang>[A-Za-z]{2})_(?P<run>\d+)\.tsv$", re.IGNORECASE)
DEFAULT_TEST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "languages", "final")

csv.field_size_limit(sys.maxsize)


class Report:
    def __init__(self):
        self.errors, self.warnings, self.infos = [], [], []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    def info(self, msg):
        self.infos.append(msg)


def load_expected_ids(test_dir, report):
    """Return {lang: ordered list of IDs}, from the official test files if present, else from ID_COUNTS."""
    expected = {lang: [f"{lang}_disinfo_shared_task_{i}" for i in range(1, n + 1)] for lang, n in ID_COUNTS.items()}
    if not os.path.isdir(test_dir):
        if test_dir != DEFAULT_TEST_DIR:
            report.warn(f"Test data directory not found ({test_dir}); using the built-in ID ranges.")
        return expected
    for lang in LANGS:
        files = glob.glob(os.path.join(test_dir, f"{lang}_slavicnlp_disinfo_*_test_data.tsv"))
        if not files:
            report.warn(f"No test file found for {lang} in {test_dir}; using the built-in ID range.")
            continue
        with open(files[0], encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f, delimiter="\t"))
        expected[lang] = [r[0] for r in rows[1:] if r]
    return expected


def check_zip_name(zip_path, report):
    name = os.path.basename(zip_path)
    m = ZIP_RE.match(name)
    if not m:
        report.error(f"ZIP file name '{name}' must be '<team_name>_submission.zip'.")
        return None
    team = m.group("team")
    if re.search(r"\s", team):
        report.warn(f"Team name '{team}' contains whitespace; avoid spaces in file names.")
    if not re.fullmatch(r"[\w.\-]+", team):
        report.warn(f"Team name '{team}' contains unusual characters; use letters, digits, '-', '_' only.")
    return team


def check_member_names(zf, team, report):
    """Return (readme_name or None, {(lang, run): member_name})."""
    preds, readme = {}, None
    names = [i.filename for i in zf.infolist() if not i.is_dir()]
    if not names:
        report.error("ZIP archive is empty.")
        return None, preds
    for info in zf.infolist():
        name = info.filename
        if info.is_dir():
            continue
        base = os.path.basename(name)
        if name.startswith("__MACOSX/") or base == ".DS_Store" or base.startswith("._"):
            report.warn(f"'{name}' is OS metadata junk; please remove it from the archive.")
            continue
        if "/" in name:
            report.error(f"'{name}' is inside a folder; all files must be at the top level of the ZIP.")
            continue
        if base == f"{team}_README.txt" if team else False:
            readme = name
            continue
        if team and re.fullmatch(r".+_README\.txt", base, re.IGNORECASE):
            report.error(f"README is named '{base}' but must be exactly '{team}_README.txt'.")
            continue
        m = PRED_RE.match(base)
        if not m:
            report.error(f"Unexpected file '{base}': allowed files are '<LANG>_<run>.tsv' and '{team or '<team_name>'}_README.txt'.")
            continue
        lang, run = m.group("lang"), int(m.group("run"))
        if lang != lang.upper() or base != f"{lang}_{run}.tsv":
            report.error(f"'{base}': language code must be uppercase and run id must have no leading zeros "
                         f"(expected '{lang.upper()}_{run}.tsv').")
        lang = lang.upper()
        if lang not in LANGS:
            report.error(f"'{base}': invalid language code '{lang}' (valid: {', '.join(LANGS)}).")
            continue
        if not 1 <= run <= MAX_RUNS:
            report.error(f"'{base}': run id {run} is invalid (valid: 1..{MAX_RUNS}; max {MAX_RUNS} runs per language).")
            continue
        if (lang, run) in preds:
            report.error(f"Duplicate prediction file for {lang} run {run}: '{base}'.")
            continue
        preds[(lang, run)] = name

    if not team:
        pass
    elif readme is None:
        report.error(f"Missing required README file '{team}_README.txt'.")
    if not preds:
        report.error("No valid prediction files found (expected e.g. 'PL_1.tsv').")

    by_lang = defaultdict(list)
    for lang, run in preds:
        by_lang[lang].append(run)
    for lang, runs in sorted(by_lang.items()):
        runs.sort()
        if runs != list(range(1, len(runs) + 1)):
            report.error(f"{lang}: run ids must be sequential starting from 1, found {runs}.")
    return readme, preds


def check_readme(zf, name, report):
    raw = zf.read(name)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        report.error(f"'{name}' is not valid UTF-8.")
        return
    if not text.strip():
        report.error(f"'{name}' is empty.")
        return
    if not re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text):
        report.warn(f"'{name}' does not seem to contain a contact e-mail address.")
    if len(text.split()) < 15:
        report.warn(f"'{name}' is very short; it should list team members/affiliations, a contact e-mail "
                    f"and a description of each run (incl. external data / pre-trained / LLM models used).")
    runs_mentioned = set(re.findall(r"\b[A-Z]{2}_\d\b", text))
    report.info(f"README mentions runs: {', '.join(sorted(runs_mentioned)) or 'none'}")


def check_prediction(zf, member, lang, run, expected_ids, report):
    tag = f"{lang}_{run}.tsv"
    raw = zf.read(member)
    if raw.startswith(b"\xef\xbb\xbf"):
        report.error(f"{tag}: file starts with a UTF-8 BOM; save as plain UTF-8 without BOM.")
        raw = raw[3:]
    if not raw.strip():
        report.error(f"{tag}: file is empty.")
        return
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        report.error(f"{tag}: not valid UTF-8 ({e}).")
        return
    if "\r" in text:
        report.warn(f"{tag}: contains Windows line endings (CRLF); LF is recommended.")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if lines[0].split("\t") != HEADER:
        report.error(f"{tag}: header must be exactly '{HEADER[0]}<TAB>{HEADER[1]}', found {lines[0]!r}.")
        if "," in lines[0] and "\t" not in lines[0]:
            report.error(f"{tag}: looks comma-separated; use TAB as the separator.")
            return
    ids, bad_cols, bad_vals, blank, seen, dups = [], [], [], [], set(), []
    counts = {"0": 0, "1": 0}
    for n, line in enumerate(lines[1:], start=2):
        if not line.strip():
            blank.append(n)
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            bad_cols.append((n, len(parts)))
            continue
        rid, flag = parts
        if rid != rid.strip() or '"' in rid:
            report.error(f"{tag} line {n}: ID {rid!r} has surrounding whitespace or quotes.")
        if rid in seen:
            dups.append(rid)
        seen.add(rid)
        ids.append(rid)
        if flag in counts:
            counts[flag] += 1
        else:
            bad_vals.append((n, flag))

    def show(items, limit=5):
        return ", ".join(map(str, items[:limit])) + (f", ... (+{len(items) - limit} more)" if len(items) > limit else "")

    if blank:
        report.error(f"{tag}: {len(blank)} blank line(s) inside the file (lines {show(blank)}).")
    if bad_cols:
        report.error(f"{tag}: {len(bad_cols)} line(s) do not have exactly 2 tab-separated columns "
                     f"(line, columns): {show(bad_cols)}.")
    if bad_vals:
        report.error(f"{tag}: {len(bad_vals)} invalid disinformation_flag value(s); only integers 0 or 1 are "
                     f"allowed, not e.g. '1.0', 'True', empty (line, value): {show(bad_vals)}.")
    if dups:
        report.error(f"{tag}: {len(set(dups))} duplicated ID(s): {show(sorted(set(dups)))}.")

    exp = set(expected_ids[lang])
    missing = [i for i in expected_ids[lang] if i not in seen]
    extra = sorted(seen - exp)
    if missing:
        report.error(f"{tag}: {len(missing)} ID(s) from the test set are missing: {show(missing)}.")
    if extra:
        report.error(f"{tag}: {len(extra)} ID(s) not present in the test set: {show(extra)}.")
    if not missing and not extra and not dups and len(ids) == len(exp) and ids != expected_ids[lang]:
        report.warn(f"{tag}: IDs are valid but in a different order than the test file (allowed).")

    total = counts["0"] + counts["1"]
    if total:
        report.info(f"{tag}: {len(ids)} rows, flag=1: {counts['1']} ({100 * counts['1'] / total:.1f}%), "
                    f"flag=0: {counts['0']}")
        if counts["1"] == 0 or counts["0"] == 0:
            report.warn(f"{tag}: all predictions are '{'1' if counts['0'] == 0 else '0'}'; "
                        f"F1 for the disinformation class will be degenerate. Is this intended?")


def check(zip_path, test_dir):
    report = Report()
    if not os.path.isfile(zip_path):
        report.error(f"File not found: {zip_path}")
        return report, True
    team = check_zip_name(zip_path, report)
    if not zipfile.is_zipfile(zip_path):
        report.error("File is not a valid ZIP archive.")
        return report, True
    expected = load_expected_ids(test_dir, report)
    try:
        with zipfile.ZipFile(zip_path) as zf:
            if any(i.flag_bits & 0x1 for i in zf.infolist()):
                report.error("ZIP archive is password-protected; submit it without encryption.")
                return report, True
            bad = zf.testzip()
    except Exception as e:  # damaged data and unsupported compression raise many different types
        report.error(f"Cannot read ZIP archive: {e}")
        return report, True
    if bad:
        report.error(f"Corrupted member in ZIP: {bad}")
        return report, True
    with zipfile.ZipFile(zip_path) as zf:
        readme, preds = check_member_names(zf, team, report)
        if readme:
            check_readme(zf, readme, report)
        for (lang, run), member in sorted(preds.items()):
            check_prediction(zf, member, lang, run, expected, report)
    langs = sorted({l for l, _ in preds})
    report.info(f"Team: {team or 'unknown'}; languages: {', '.join(langs) or 'none'}; prediction files: {len(preds)}")
    missing_langs = [l for l in LANGS if l not in langs]
    if preds and missing_langs:
        report.warn(f"No submission for: {', '.join(missing_langs)} (allowed; participation in every language "
                    f"is optional).")
    return report, False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zip_path", help="path to <team_name>_submission.zip")
    ap.add_argument("--test-dir", default=DEFAULT_TEST_DIR,
                    help="optional directory with the official *_test_data.tsv files (default: %(default)s)")
    args = ap.parse_args()

    report, fatal = check(args.zip_path, args.test_dir)
    for m in report.infos:
        print(f"[INFO]    {m}")
    for m in report.warnings:
        print(f"[WARNING] {m}")
    for m in report.errors:
        print(f"[ERROR]   {m}")
    print()
    print(f"Summary: {len(report.errors)} error(s), {len(report.warnings)} warning(s).")
    if report.errors:
        print("RESULT: INVALID - this submission would NOT be evaluated. Fix the errors above.")
        return 2 if fatal else 1
    print("RESULT: OK - submission conforms to the required format."
          + (" (review the warnings above)" if report.warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
