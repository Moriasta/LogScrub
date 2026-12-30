# LogScrub

[中文](#中文) | [English](#english)

## 中文

把日誌貼到問題回報或聊天工具之前，先遮掉裡面的敏感資訊。全程在本機執行，不上傳資料、不覆寫原檔。

可以遮罩 API 金鑰與登入憑證、私鑰、Cookie、Email、電話、信用卡號、IP 與 MAC 位址，以及路徑裡的使用者名稱。完整規則用 `--list` 查看。

相同的內容會換成相同的代號，所以遮罩後仍看得出前後關聯。例如

    login amy@example.com from 203.0.113.7
    retry amy@example.com

會變成

    login <EMAIL_1> from <IPV4_1>
    retry <EMAIL_1>

工具只會遮掉規則認得的格式，分享前請再自己看過一次。

### 使用

需要 Python 3.10 以上，不用安裝其他套件。

    python scrub.py --list
    python scrub.py app.log
    python scrub.py --out app.clean.log app.log
    python scrub.py --only email_addr --only auth_header trace.txt
    python scrub.py --summary app.log

- 結果預設顯示在終端機，用 `--out` 寫到新檔案。輸出檔已存在時會停止，加 `--force` 才會取代。
- 檔名用 `-` 表示從標準輸入讀取。
- `--only` 只跑指定規則，`--exclude` 略過指定規則，兩者都可重複使用。
- `--summary` 在標準錯誤輸出列出各規則遮了幾筆，不會顯示原始內容。
- 只支援 UTF-8。

結束代碼：`0` 完成，`2` 輸入或用法錯誤。

### 新增規則

在 `rules/` 加一個 Python 模組，內容包含一行 docstring、`LABEL`、整數 `PRIORITY`（範圍重疊時數字大的優先）、逐筆產生 `(start, end)` 字元位置的 `find_spans(text)`，以及由 `(input_text, expected_output)` 組成的 `CASES`。送出前先跑測試

    python -m unittest -v test_rules

## English

LogScrub masks sensitive information in logs before you paste them into bug reports or chat tools. It runs entirely on your machine, uploads nothing and never modifies the input files.

It covers API keys and login credentials, private keys, cookies, email addresses, phone numbers, payment card numbers, IP and MAC addresses, and usernames in file paths. Run `--list` for all rules.

Identical values get the same placeholder, so you can still follow what happened. For example

    login amy@example.com from 203.0.113.7
    retry amy@example.com

becomes

    login <EMAIL_1> from <IPV4_1>
    retry <EMAIL_1>

Only formats known to the rules are masked, so review the result before sharing it.

### Usage

Requires Python 3.10 or later. No other packages needed.

    python scrub.py --list
    python scrub.py app.log
    python scrub.py --out app.clean.log app.log
    python scrub.py --only email_addr --only auth_header trace.txt
    python scrub.py --summary app.log

- Output goes to the terminal by default. Use `--out` to write a new file. An existing output file is only replaced with `--force`.
- Pass `-` as the file name to read from standard input.
- `--only` runs selected rules and `--exclude` skips them. Both are repeatable.
- `--summary` prints redaction counts per rule to standard error without showing the matched values.
- Input must be UTF-8.

Exit codes: `0` completed, `2` input or usage error.

### Adding rules

Add a Python module in `rules/` with a one-line docstring, `LABEL`, integer `PRIORITY` (higher wins when spans overlap), a `find_spans(text)` generator yielding `(start, end)` character offsets, and `CASES` pairs of `(input_text, expected_output)`. Run the tests before submitting

    python -m unittest -v test_rules
