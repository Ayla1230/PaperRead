# pApeR RReader（Ayla1230）

這是 Ayla 的獨立專案 pApeR RReader（github.com/Ayla1230/pApeR-RReader），2.0.0 起從她的 PaperRead 修改版獨立出來；最早是從 [YuriyLin/PaperRead](https://github.com/YuriyLin/PaperRead) fork 出來的修改版：論文閱讀、翻譯、批注與文獻管理工具。後端是 Python 套件 `easyread`（指令名稱沿用 `easyread`），前端在 `easyread/web/`，桌面版是 `electron/`。

## 最重要的規則

- **盡量不動上游原作者的程式碼。** 優先只改 Ayla 自己加的功能。如果非改上游原有的邏輯不可，先說明要改哪裡、為什麼，改動越小越好。
  - 想知道某個檔案原本上游長什麼樣：
    `git fetch --depth 1 https://github.com/YuriyLin/PaperRead HEAD && git diff FETCH_HEAD -- <檔案>`
- Ayla 沒有在本機裝 Python，主要靠雲端工作階段改程式、靠 GitHub Actions 測試和打包。回覆時用繁體中文，說明要白話，少用術語。
- 安裝檔一律從 GitHub Releases 下載，不要叫她在本機自己打包。

## 跑測試

```bash
python -m pip install -e .
python -m unittest discover tests -v
node --test tests/test_*.cjs
python scripts/i18n_check.py      # 介面文字有沒有漏套翻譯
```

改了功能或修了 bug，盡量在 `tests/` 補一個測試。

## 提交怎麼標（分清楚原作者和修改版）

原作者底稿是提交 `60a645f`（2026-10-27），修改內容整理在 `docs/MODIFICATIONS.md`。每筆提交只放一類，開頭標明：

- `fix:` 缺陷修正
- `feat:` 新功能
- `ui:` 介面與操作
- `perf:` / `test:` / `ci:` / `chore:` / `docs:` 加速、測試、打包、雜項、文件

改到原作者的檔案時，提交說明最後加一行 `動到原作者：檔名`。新增功能、修正或介面修改後，順手把那一項補進 `docs/MODIFICATIONS.md`。

## 介面文字（中英雙語）

- 程式碼裡只寫中文，外面套一層：前端 `PR.t("已匯入 {n} 篇", { n })`，後端 `tr("已匯入 {n} 篇", n=n)`。
- 英文寫在 `easyread/web/i18n/en.json`。
- 給模型的提示詞等不該翻的中文，在那一行末尾加註解 `i18n-ok`。

## 版本號與 CHANGELOG

發版時版本號要**三個地方一起改**，不能漏：

- `package.json` 的 `"version"`
- `pyproject.toml` 的 `version`
- `easyread/__init__.py` 的 `__version__`

`CHANGELOG.md` 最上面新增一節，格式照舊：

```
## v2.0.1（2027-01-05，pApeR RReader）

- 用一般使用者看得懂的話寫改了什麼。
```

發版流程用 `/release` skill。

## 發版與打包

推送 `v*` 標籤（例如 `v1.6.12`）會觸發 `.github/workflows/release.yml`，自動打包 Windows / Linux / macOS 安裝檔。推送到 `main` 會觸發 `test.yml` 跑測試。

## 不要提交的檔案

測試或執行時會產生 `api_usage.json` 這類用量紀錄、`config.json`、`library/` 等本機資料，不要加進 git。
