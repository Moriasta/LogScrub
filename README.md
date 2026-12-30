# LogScrub

在本機離線遮罩日誌、設定檔與錯誤追蹤中的敏感資訊，不上傳資料、不覆寫原檔。只需要 Python 3.10 以上。

    python scrub.py --list
    python scrub.py app.log
    python scrub.py --out app.clean.log app.log
    python scrub.py --only email_addr --only auth_header trace.txt
    python scrub.py --summary app.log
    python -m unittest -v test_rules

LogScrub redacts sensitive tokens, credentials, addresses and local usernames
from UTF-8 text in memory before you paste logs into bug reports or chat tools.

Identical values within one run receive deterministic placeholders such as
`<EMAIL_1>` and `<EMAIL_2>` so request flows remain traceable without exposing
raw values. Input files are never modified in place. Pass `-` to read from
standard input, or `--out` to write to a new file (`--force` allows replacing
an existing output file).

Use `--list` to inspect installed rules, `--only` to run selected rules,
`--exclude` to skip specific rules, and `--summary` to print redaction counts
per rule to standard error without printing matched secrets. Exit codes: `0`
completed, `2` input or usage error.

## Adding rules

Add a Python module in `rules/` with a one-line docstring, `LABEL`, integer
`PRIORITY` (higher runs first when spans overlap), a `find_spans(text)`
generator yielding `(start, end)` character offsets, and `CASES` pairs of
`(input_text, expected_output)`. Run the unit test command above to verify.
