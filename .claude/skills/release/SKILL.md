---
name: release
description: 發佈 PaperRead 修改版的新版本：改三處版本號、寫 CHANGELOG、跑測試、打標籤觸發 GitHub Actions 打包安裝檔。Ayla 說「發版」「出新版」「打包」「release」時使用。
---

# 發佈新版本

照順序做，每一步做完再做下一步。

## 1. 決定版本號

- 讀 `package.json` 目前的版本。
- 預設只加最後一碼（例如 1.6.11 → 1.6.12）。如果這版有大功能，先問 Ayla 要不要改成加中間那碼。

## 2. 整理這版改了什麼

- 用 `git log` 找出上一個版本標籤之後的提交（標籤不在本機就 `git fetch --tags --depth 50`）。
- 用一般使用者看得懂的白話中文，一點一句，寫成 CHANGELOG 的項目。不寫檔名和函式名稱。

## 3. 改版本號（三處都要改）

- `package.json` 的 `"version"`
- `pyproject.toml` 的 `version`
- `easyread/__init__.py` 的 `__version__`

改完用 `grep -n "新版本號" package.json pyproject.toml easyread/__init__.py` 確認三處一致。`package-lock.json` 開頭兩處 `"version"`（整份檔案的和 `packages[""]` 的）也一起改。

## 4. 寫 CHANGELOG

在 `CHANGELOG.md` 的 `# 更新紀錄` 下面、上一版的前面加：

```
## vX.Y.Z（YYYY-MM-DD，Ayla1230 修改版）

- ……
```

日期用台北時間今天。

## 5. 跑測試

```bash
python -m pip install -e . -q
python -m unittest discover tests
node --test tests/test_*.cjs
python scripts/i18n_check.py
```

有失敗就停下來告訴 Ayla，不要發版。

## 6. 提交並打標籤

先把要提交的內容和版本號給 Ayla 看，**她說好之後**才做：

```bash
git add package.json package-lock.json pyproject.toml easyread/__init__.py CHANGELOG.md
git commit -m "chore: release vX.Y.Z"
git push origin HEAD
git tag vX.Y.Z
git push origin vX.Y.Z
```

推送標籤後，GitHub Actions 會開始打包。告訴 Ayla 大約要等多久，以及打包好之後去 Releases 頁面下載安裝檔。
