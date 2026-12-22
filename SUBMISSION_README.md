# Shared Task on Disinformation Detection: Submission Procedure

## Introduction

This document describes the submission procedure for the [Shared Task on Disinformation Detection in Texts for English and Slavic Languages](https://slavicnlp.github.io/disinformation-detection.html), at the [SlavicNLP 2027 Workshop](https://bsnlp.cs.helsinki.fi/index.html) held in conjunction with the [EACL 2027 Conference](https://2027.eacl.org/).

## Submission Procedure

1. **Test data.** Participants receive test data in English and 3 Slavic languages (Polish, Russian, Slovak) on 21 December 2026. For each language there is one UTF-8 encoded, tab-separated file named:

   `<LANGUAGE_CODE>_slavicnlp_disinfo_<language>_test_data.tsv`

   | Language | File | Articles | ID range |
   |----------|------|----------|----------|
   | English | `EN_slavicnlp_disinfo_english_test_data.tsv` | 400 | `EN_disinfo_shared_task_1` … `_400` |
   | Polish  | `PL_slavicnlp_disinfo_polish_test_data.tsv`  | 300 | `PL_disinfo_shared_task_1` … `_300` |
   | Russian | `RU_slavicnlp_disinfo_russian_test_data.tsv` | 200 | `RU_disinfo_shared_task_1` … `_200` |
   | Slovak  | `SK_slavicnlp_disinfo_slovak_test_data.tsv`  | 200 | `SK_disinfo_shared_task_1` … `_200` |

   Each file has a header row and one record per article with three tab-delimited columns:

   `slavicnlp_id`, `article_title`, `article_body`

   Note that `article_title` / `article_body` may be quoted and may contain line breaks; parse the files with a proper TSV/CSV reader (e.g. `pandas.read_csv(path, sep="\t", encoding="utf-8")`), not line by line. When writing predictions, also use UTF-8 and no additional index column (e.g. `df.to_csv(path, sep="\t", index=False, encoding="utf-8")`).

   The task is to produce, for every article, a binary prediction:

   - `disinformation_flag` = `1` – the article is classified as disinformation,
   - `disinformation_flag` = `0` – the article is classified as credible information.

2. **Prediction file format.** Each prediction file must be a UTF-8 encoded TSV file with a header row and exactly two columns:

   ```
   slavicnlp_id	disinformation_flag
   PL_disinfo_shared_task_1	0
   PL_disinfo_shared_task_2	1
   ```

   - `slavicnlp_id` must match the IDs in the corresponding test file; every ID must appear exactly once, with no missing, extra, or duplicated IDs.
   - `disinformation_flag` must be `0` or `1` provided as `int` (integer).

3. **Submission format.** Participants must submit their responses as a standard `.zip` archive.

4. **ZIP file naming convention.** The ZIP file must be named:

   `<team_name>_submission.zip`

   e.g. `XY-NLP-Lab_submission.zip`

5. **Contents of the ZIP file.** One prediction file per language and run, named:

   `<LANGUAGE_CODE>_<run_id>.tsv`

   e.g. `PL_1.tsv`, `PL_2.tsv`, `EN_1.tsv` for two system responses in Polish and one in English.

   - Valid language codes: `EN`, `PL`, `RU`, `SK`
   - Valid run IDs: sequential positive integers starting with 1: `1`, `2`, `3`, `4`, `5` (**maximum of 5 responses per language**)
   - Participating in all languages is not mandatory; submit only the languages you want evaluated.

6. **README file.** A file named `<team_name>_README.txt` must be included in the ZIP archive, containing:

   - team name and the names/affiliations of team members,
   - a contact e-mail address,
   - a short description of each run (e.g. `PL_1`: fine-tuned XLM-R; `PL_2`: LLM zero-shot), including whether external data or pre-trained/LLM models were used

   Example archive:

   ```
   XY-NLP-Lab_submission.zip
   ├── XY-NLP-Lab_README.txt
   ├── EN_1.tsv
   ├── PL_1.tsv
   ├── PL_2.tsv
   ├── RU_1.tsv
   └── SK_1.tsv
   ```

7. **Check your submission.** Before sending your ZIP file, we recommend validating its format with the submission checker, available at [https://github.com/ArkadiusDS/DisinfoSharedTask-Checker](https://github.com/ArkadiusDS/DisinfoSharedTask-Checker):

   ```bash
   python check_submission.py <team_name>_submission.zip
   ```

   or, with [uv](https://docs.astral.sh/uv/):

   ```bash
   uv run check_submission.py <team_name>_submission.zip
   ```

   The checker verifies the format only; it does not score your predictions.

8. **Submission portal.** Participants must send the ZIP file via email to [kolos.ann@gmail.com](mailto:kolos.ann@gmail.com), adding [contact@amodzelewski.com](mailto:contact@amodzelewski.com) and [bsnlp@cs.helsinki.fi](mailto:bsnlp@cs.helsinki.fi) in CC.

9. **Deadline.** Submissions must be made by 7 January 2027 AoE. Late submissions will not be evaluated.

10. **Evaluation.** The official evaluation metric is the **F1-score for the disinformation class**, computed separately for each language. Results will be sent to participants who successfully submitted a few days after the deadline and published on the shared task web page after the test phase ends.

11. **System description papers.** Participants should submit a system description paper (not obligatory but highly recommended) following the instructions on the [Slavic NLP 2027 workshop page](https://bsnlp.cs.helsinki.fi/call-for-papers.html) (further instructions will be sent shortly). At least one co-author of a system description paper will be asked to review a system paper of another team. Upon acceptance shared task system paper will be included in Proceedings of SlavicNLP Workshop

For any further questions, please email both [bsnlp@cs.helsinki.fi](mailto:bsnlp@cs.helsinki.fi) and [contact@amodzelewski.com](mailto:contact@amodzelewski.com).

> **Invalid format warning:** Submissions that do not follow the required format (including file naming conventions, file types, structure, and content format, as described in this document) will not be evaluated.
