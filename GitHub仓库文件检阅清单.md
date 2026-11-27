# GitHub 仓库文件检阅清单

检阅对象：`https://github.com/xiaocao907/skincare-selection-tool` 已上传的 231 个文件
检阅时间：2026-11-27
目的：删除旧版文件，只保留最新版

---

## 一、核心判断：v16 最新版的"有效交付集"是什么

当前系统实际运行所依赖的**最新版文件**只有这几类：

| 类别 | 最新版文件 | 作用 |
| --- | --- | --- |
| 发布页 | `publish/index.html`、`publish/admin.html`、`publish/tool-guide-v15.html` | 线上运行的三个页面 |
| 源看板 | `overseas-selection-v15.html` | 生成 publish/index.html 的源文件 |
| 源生成器 | `data/generate_secure_app.py` | 生成前端发布页 |
| 导入内核 | `data/import_core.js` | Excel 品类导入逻辑 |
| 测试套件 | `data/test_v15.js`、`test_auth_v16.js`、`test_admin_v16.js`、`test_import_core.js`、`test_admin_import.js`、`test_cloud_load.js` | 6 套测试（144 项） |
| 说明文档 | `v16-更新说明.md`、`上传到GitHub-操作指南.md` | 版本说明与操作指引 |
| 数据源 | `关键词/`（20个）、`当前综合数据/`（9个） | 关键词与卖家精灵数据 |

---

## 二、A 类：确定是旧版，建议删除（共 100 个）

这些是开发过程中的历史版本和改动前备份，功能已被最新版完全替代，无任何运行时依赖。

### A1. 根目录旧版 HTML —— 12 个
```
overseas-selection-v6.html  ~  overseas-selection-v14.html   （9 个：v6/v7/v8/v9/v10/v11/v12/v13/v14）
overseas-selection-amazon.html
overseas-selection-final.html
overseas-selection-verified.html
overseas-skincare-selection.html
tool-guide-v13.html
tool-guide-v14.html
```
保留最新版：`overseas-selection-v15.html`、`tool-guide-v15.html`（在 publish 内也有一份）

### A2. data 目录 `*.before-*` 改动前备份 —— 61 个
所有 `v15.before-*`、`v16.before-*`、`v17~v28.before-*`、`guide-*.before-*`、`admin-v17.before-*`、`generate_secure_app.before-*` 等，均为每次改动前的快照备份。
保留最新版：`generate_secure_app.py`、`admin-demo.html`、`import_core.js` 等现行文件。

### A3. 旧版构建脚本 —— 8 个
```
data/build_v7.py ~ data/build_v14.py
```
保留最新版：`data/build_v15.py`、`data/build_guide_v15.py`

### A4. 旧版测试脚本 —— 5 个
```
data/test_v13.js、data/test_v14.js
data/test_v15.before-priority.js、test_v15.before-remove-pf.js、test_v15.before-single-grade.js
```
保留最新版：`data/test_v15.js` 及 v16 各测试

### A5. 临时调试/输出文件 —— 6 个
```
data/_dbg.js、data/_dump_data.js、data/_v15_script.js、data/dump_data.js
data/inspect_output.txt、data/rebuild_output.txt
根目录/测试.txt（0 字节空文件）
```

---

## 三、B 类：需你判断保留与否（不建议删，但可精简）

这些是**数据或辅助脚本**，不是"旧版本"，删掉可能丢失信息。列出供你决定：

### B1. 历史数据/ 目录（8 个 xlsx，约 28MB）
与 `当前综合数据/` 同名但内容不同（历史原始导出更大，当前是清洗后的精简版）。
- 若你确认"当前综合数据"已够用，可删整个 `历史数据/` 目录以瘦身。
- 若想保留数据溯源，建议保留。

### B2. 当前综合数据/ 里的明确废文件（1 个）
```
当前综合数据/面部精华液-卖家精灵（实为爽肤水误导出·勿用）.xlsx
```
文件名已标注"勿用"，可删。（另有 `面部精华液当前-卖家精灵.xlsx` 是正确版本，保留）

### B3. data 目录数据处理脚本与 JSON（约 40+ 个）
`clean_reviews.py`、`patch_*.py`、`diag_*.py`、`eval_*.py` 等脚本，以及 `amazon_*.json`、`reviews_*.json`、`pain_*.json`、`score_*.json` 等数据文件。
- 这些是**生成数据的中间产物和原始数据**，不是软件旧版本。
- 建议保留（删了无法复现数据）；若只想要"能运行的成品"，可全部删掉，只留 A 类清理后的核心集。

### B4. 演示版文件（3 个）
`data/admin-demo.html`、`data/user-demo.html`、`data/cloud_payload.json`
本地演示用，不发布。可保留作参考。

---

## 四、建议方案

**推荐执行**：删除 A 类全部 100 个（确定旧版），B 类默认保留。这样仓库从 231 个文件精简到约 131 个，全部为最新版与必要数据。

如果你想更彻底（只留能运行的成品），可再删 B 类，仓库精简到约 30 个文件。

---

## 五、请确认

1. A 类 100 个旧版文件是否全部删除？（推荐：删）
2. B1 历史数据/ 是否删除？（推荐：保留）
3. B3 数据处理脚本与 JSON 是否删除？（推荐：保留）
4. B2 那个"勿用"的误导出文件是否删除？（推荐：删）

确认后我立即执行删除并推送到 GitHub。
