# DisinfoSharedTask-Checker

Please note that this is the first time this checker is being used for the Shared Task, and it has not yet been
comprehensively tested. If you encounter any issues or have suggestions, please contact the checker author at
[contact@amodzelewski.com](mailto:contact@amodzelewski.com) or
[arkadius.modzelewski@gmail.com](mailto:arkadius.modzelewski@gmail.com), with
[kolos.ann@gmail.com](mailto:kolos.ann@gmail.com) in CC.

Check your submission ZIP for the Shared Task on Disinformation Detection **before** you send it.
The required format is described in [SUBMISSION_README.md](SUBMISSION_README.md).

The checker only checks the format. It does not score your predictions and contains no correct labels.

## Requirements

Python 3 or [uv](https://docs.astral.sh/uv/). No extra packages and no test data are needed.

## Usage

With Python:

```bash
python check_submission.py <team_name>_submission.zip
```

If `python` is not found, use `python3`.

With uv:

```bash
uv run check_submission.py <team_name>_submission.zip
```

If you don't have uv yet, see the [installation guide](https://docs.astral.sh/uv/getting-started/installation/).
Inside this repository, uv uses the Python version set for the project (3.13) and downloads it if needed.

To try it on the included example (`python` can be used instead of `uv run`):

```bash
uv run check_submission.py Example-Team_submission.zip
```

The output ends with:

```
Summary: 0 error(s), 0 warning(s).
RESULT: OK - submission conforms to the required format.
```

## Reading the output

| Message | Meaning |
|---------|---------|
| `[ERROR]` | Must be fixed. A submission with errors will not be evaluated. |
| `[WARNING]` | Allowed, but check that it is intended (e.g. a language was not submitted, or all predictions are the same). |
| `[INFO]` | Summary of what was found, such as the number of rows and labels in each file. |

## Options

| Option | Effect |
|--------|--------|
| `--test-dir DIR` | Check IDs against the `*_test_data.tsv` files in `DIR` instead of the built-in ID ranges. |

The options work the same way with `uv run`. Example:

```bash
python check_submission.py <team_name>_submission.zip --test-dir path/to/test_data
```

## What is checked

- The ZIP is named `<team_name>_submission.zip`, can be read and is not password-protected.
- All files are at the top level of the ZIP, not inside a folder.
- `<team_name>_README.txt` is included, is not empty and is UTF-8 encoded.
- Prediction files are named `<LANG>_<run>.tsv`, where `<LANG>` is `EN`, `PL`, `RU` or `SK` and run IDs are
  1 to 5, with no gaps.
- Each prediction file is UTF-8 without BOM, tab-separated, with the header `slavicnlp_id`, `disinformation_flag`.
- Every test ID appears exactly once: EN 1–400, PL 1–300, RU 1–200, SK 1–200.
- Every `disinformation_flag` is `0` or `1`.

The text of your README file is only lightly checked (you get a warning if it is very short or has no contact
e-mail). Make sure it contains everything listed in [SUBMISSION_README.md](SUBMISSION_README.md).

## Exit codes

| Code | Meaning |
|------|---------|
| `0` | No errors. |
| `1` | Errors found. |
| `2` | The file could not be checked (e.g. not found or not a readable ZIP), or the command was wrong. |