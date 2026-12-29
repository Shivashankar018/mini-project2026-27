# Karnataka Exam Question Bank

This is an offline question bank for KPSC and KEA previous-year papers. The result is one HTML file that opens in a browser with no internet connection.

The page contains:

- 1,500 KPSC questions and 2,272 KEA questions.
- A subject, topic and subtopic for each question.
- English, Kannada and two-language views.
- Practice, timed tests, search, a dashboard and a page scanner.

These scripts make version 1.3 of the page from version 1.1.

## Folder layout

| Folder | Contents |
|---|---|
| `app/` | The page shell: `app_head.html` (CSS and markup) and `app_tail.html` (JavaScript). The build puts the data between these two files. |
| `scripts/` | Python scripts for the build, translation, topic and test steps. |
| `source/` | `Karnataka_Exam_QuestionBank_1_1.html`, the original page. It contains the KPSC data, the page scans and the raw KEA data. |
| `work/` | The working folder for files that the build makes. Git does not track it. |
| `models/` | The translation model. Git does not track it. |
| `out/` | Built pages. Git does not track it. |

The scripts find `work/` and `models/` next to `scripts/`. To use other folders, set the environment variables `QB_WORK` and `QB_MODEL`.

## Requirements

- Python 3.11 or later.
- Node.js (only for the JavaScript syntax check).
- Google Chrome (only for the browser tests).
- The Python packages in `requirements.txt`: `pip install -r requirements.txt`, then `playwright install` for the tests.
- An NLLB-200 distilled 1.3B model in CTranslate2 int8 format in `models/nllb13/`, with its tokenizer files. The scripts load the weights only. They do not run code that comes with a model.

## Build steps

Run all commands from the repository root.

1. Set up the working folder:
   ```
   mkdir -p work out
   cp source/Karnataka_Exam_QuestionBank_1_1.html work/qb.html
   python3 scripts/make_taxonomy.py      # writes work/kpsc_taxonomy.json
   python3 scripts/extract_kea.py        # writes work/kea_raw.json
   python3 scripts/prep_segments.py work/kea_raw.json work/kea_segments.json
   ```
2. Translate all KEA text, English to Kannada and Kannada to English. This step takes a long time:
   ```
   python3 scripts/run_mt.py             # writes work/mt_cache.jsonl
   ```
3. Do the first build, which makes the bilingual KEA data:
   ```
   python3 scripts/build.py out/first_pass.html   # writes work/kea_data_bilingual.json and work/mt_missing.json
   ```
4. Translate the missing pieces. Do this step and step 3 again until `missing pieces 0`:
   ```
   python3 scripts/fill_mt.py
   python3 scripts/rerank_new.py
   python3 -I scripts/reselect_short.py
   ```
5. Do the second build. It splits glued questions, makes the match tables and statement lists, sets the topics and changes Kannada digits to 1 2 3:
   ```
   python3 scripts/build2.py out/Karnataka_Exam_QuestionBank_1_3.html
   ```
   The build makes new text that needs translation. Do step 4 again, then do step 5 again. Continue until the build shows `missing pieces 0`.
6. Correct the topics by hand (optional):
   ```
   python3 -I scripts/review_list.py IE,KE           # list questions by topic (comma-separated subject codes)
   python3 -I scripts/ov.py <<'EOF'
   0948,0942 IE:Inflation | Consumer Price Index
   EOF
   ```
   Each line has question numbers, then `CODE:Topic | Subtopic`. `ov.py` checks the topic against `work/kpsc_taxonomy.json` and saves it in `work/topic_overrides.json`. Do step 5 again to use the corrections.

## Tests

```
python3 scripts/e2e.py "$PWD/out/Karnataka_Exam_QuestionBank_1_3.html" "$PWD/work/shots"
python3 scripts/shots_struct.py "$PWD/out/Karnataka_Exam_QuestionBank_1_3.html" "$PWD/work/shots" KEA_1882,KEA_2109,KEA_1826
```

- `e2e.py` clicks through both boards, all tabs, all three languages, a test, search, the board switch, the scanner, the theme and the phone layout. It ends with `NO ERRORS` when all checks pass. Its scanner check needs an image at `work/test_page.png`.
- `shots_struct.py` takes screenshots of match and statement questions in each language. It also checks that the page shows no Kannada digits.

## Main scripts

| Script | What it does |
|---|---|
| `mt.py` | Translation wrapper for NLLB with CTranslate2. |
| `run_mt.py`, `fill_mt.py` | Translate all segments, then the segments that are missing. |
| `rerank_short.py`, `rerank_new.py`, `reselect_short.py` | For short Kannada items, make 5 translations and keep the best one. Without this step, the model makes up text. |
| `build.py` | First build: the bilingual KEA data and the fixed wording for stock options. |
| `structure.py` | Splits glued questions. Finds match tables, pairs and statement lists, and cleans OCR marks. |
| `build2.py` | Second build: structures, topics, answer fixes, digit change and the final page. |
| `classify.py`, `ml_topic.py` | Topic rules and a TF-IDF model trained on the KPSC topic labels. |
| `translit.py` | Writes Kannada names in Latin letters, for example ಹುಬ್ಬಳ್ಳಿ to Hubballi. |
| `review_list.py`, `ov.py` | Tools to correct topics by hand. |

## Files not in this repository

- **The translation cache and the topic corrections:** `work/mt_cache.jsonl` and `work/topic_overrides.json` (2,064 corrections made by hand) were lost when the work environment was reset. A new build makes the translations again, but it cannot make the topic corrections again. The final topics are in the built version 1.3 page, in the `window.KEA_DATA=` line, so they can be extracted from that file.
- **The model:** the translation model is too large for git.
