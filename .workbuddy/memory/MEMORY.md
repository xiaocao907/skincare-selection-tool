# 项目长期约束（始终遵守）

## 核心原则（最高优先级，任何环节不得违反）
1. **数据真实**：所有展示的数据必须来自真实来源（已核实字段或明确标注的算法估算），不编造、不臆测、不伪造数字或链接。
2. **实事求是**：区分「已核实事实 / 推断 / 未知」，估算值必须标注估算属性与误差未知；不把相对排序说成绝对结论，不把估算说成真实销量。
3. **不弄虚作假**：不凑数推荐、不硬编理由（如原蓝海榜的"综合各维度靠前"兜底文案已删除）；没有符合条件的数据就如实显示为空。
4. **宁缺毋滥**：推荐类功能一律用硬门槛先筛，不满足或关键数据缺失即淘汰，绝不为凑满数量而放宽标准或填充次品。
5. **日期口径**：原始采集日期无逐条可靠记录，界面只写「未逐条记录」+ 可查整理日期 2026-11-24；不拿 Excel 文件修改时间冒充采集日。淘汰原因只用于展示，不放宽门槛。

## 应用原则
- **当前对外版本名为 1.4（不是 V16/1.3）**：发链接/口播/消息文案时，前端一律写「跨境护肤品选品决策看板 1.4」，后台写「后台管理 · 跨境护肤品开品系统」。V16 与 1.1、1.2 绝不作为当前入口链接的名称，且 GitHub 仓库已按版本保留规则删除 1.1/1.2 版本文件。每次发链接前核对文案版本号，不得沿用旧叫法。1.4 于 2026-12-02 发布到老链接，分享码 `CMNEES6IX4` 不变。
- **1.4 已上线（2026-12-02）**：把 1.3 期间的本地改动一次性上线，数据仍为 12-01 全量刷新版（未新增商品/评论）。改动：蓝海承认「新品」标签作起量证据（全库 3 款通过）；删热卖「月销 ≥1 万」绝对线（保留 P75/趋势/增长/P25 四条真实门槛）；全库热卖改为每个入榜类目取 1 款；体检卡自营占比改评论壁垒；热卖/蓝海差评按同名主题合并、原文完整保留在下方摘录；评分覆盖校正为 8 类 160/160。本地 9 套 1028 项全过。文件见 `overseas-selection-1.4.html`、`publish/index-1.4.html`、`README-1.4.md`、`1.4-更新说明.md`。上一版 1.3 回退点 `publish/index-1.3.html`（哈希 `01975264…`），发布前回退点 `data/index.html.bak-before-1.4-publish-20261202`。
- **版本保留规则（2026-12-02 起，用户拍板）**：GitHub 仓库 `xiaocao907/skincare-selection-tool`（已公开）只保留最新+上一版两个版本（当前 1.4+1.3），每次同步后跑 `python data/cleanup_versions.py --root <clone目录> --apply` 自动删除最早版本；默认 dry-run，保护清单保住后台/导入内核/通用测试。规则见 `版本保留规则.md`，clone 在 `C:\Users\cg003\WorkBuddy\2026-11-23-13-36-46`，远端 HEAD 以实际提交为准。注意仓库公开后密文与差评原文任何人可下载。
- 面向不懂电商的业务员：推荐必须附明确判断逻辑、可点开核对的原始依据、以及"热卖≠适合切入"这类防误读提示。
- 蓝海榜与热卖榜口径相反、互补：蓝海＝新品低竞争待切入；热卖＝市场验证过的标杆供对标，多属大牌、竞争激烈，不等于适合新切入。
- 涉及删除、发布、改口径、对外动作：先给方案确认后再执行。
- **发布认老应用的可靠做法（2026-11-30 公司电脑实测成功）**：发布目录用 `E:\QY\publish`、入口 `index.html`，并在 `E:\QY\publish\.workbuddy\applications.yaml` 写入老应用 locator `wbapp_OK1pOKZQpnYkB2ReDizUks` 作双保险；本次从 C 盘会话发布也成功覆盖老链接，分享码 `CMNEES6IX4` 不变。历史踩坑：家里电脑 2026-11-29 曾从错误会话目录发出新空应用 `wbapp_EWC3pvcSCjZECvksCO0A8H`（已下线、禁止使用），导致无云服务、登录与解密失效。发布后必须核对分享码；若变化立即下线回退。

## 文件资产地图（2026-11-28 全量审核 138 个文件）
- **线上运行（1.1）**：`publish/index.html`（内容等同 `index-1.1.html`，仅换行符差异）、`publish/admin.html`（共用后台）、`publish/tool-guide-1.1.html`；实际展示数据由云端 `app_data` 的 dataset+secret 决定。
- **1.2 热卖差评显示口径**：卡片只显示去重后的中文痛点主题 + 唯一原文条数；英文/西语原文完整保留在「看依据」（星级/日期/链接，不翻译不截断，多标签合并标注）。只改热卖，蓝海 `bluePainText` 旧硬截断仍在。
- **1.2 类目体检卡**：蓝海/热卖之前的类目层板块，显示样本量 N、Top3 品牌份额、趋势数据不足、字段覆盖；只体检不推荐，分母固定为本表过滤后样本。改前备份 `data/backup-1.2-before-categorycheck/`。
- **1.2 表头与统计卡**：竞品表头不显示 A- 角标（算法估算说明移到 `<th title>`，关键词区 A- 保留）；当前排序列显示单个 ↑/↓，随点击切换方向，箭头字号继承列头文字（12px，不要缩成 10px）。页头统计卡最终口径：大字 20px「近12月」+ 小字 11px「趋势月份」，字号样式不动（用户 2026-11-29 最终拍板）。改前备份 `data/backup-1.2-before-sortarrow/`，全量测试 714 项。
- **1.2 待发布（含缩略图 + P0，未上线）**：`overseas-selection-1.2.html`、`publish/index-1.2.html`、`data/_blob_1.2.b64`、`data/image_map_1.2.json`（389 个 ASIN→主图，看板命中 102）、`data/build_1.2_images.py`、`data/build_1.2_p0.py` + `data/_plain_p0.json`（P0 明文基准）、`data/generate_secure_app_1.2.py`、`data/test_1.2.js`、两份 1.2 指南、`README-1.2.md`、`1.2-更新说明.md`；改前备份 `data/backup-1.2-before-p0/`（12 个）。
- **数据上游（重建用）**：`当前综合数据/*.xlsx`（8 类；精华液真数据是「面部精华液当前-卖家精灵.xlsx」）、`历史数据/*.xlsx`（8 类趋势）、`关键词/` 20 个；`data/ss_current.json`(items/brands/sellers)、`kw_clean.json`(words→TOP20)、`pain_expand.json`(pain 与线上一致)、`reviews_expand_*`/`score_expand_*`/`pain_new`/`review_need`/`source_titles_brandlinks`/`bazhuayu_titles_brandurls`/`title_fix_bazhuayu`/`detail_serum`/`amazon_scores.json`；`import_core.js`+`admin_import_js.txt` 是后台导入内核。
- **基准/备份**：`_plain_from_blob.json`=1.1 线上解密基准兼 1.2 构建输入；`cloud_payload.json` 是旧快照（仅 serum.judge.text 一处不同）；`pain_expand.bak.json`、`admin*.bak-before-thumb-1.2` 为回退点；`account_module_*.txt` 为后台账号模块源码片段。
- **历史遗留（不参与运行）**：1.0/1.1 全套、`generate_secure_app_1.0/1.1.py`、`amazon_all`/`amazon_*`/`board_competitors`/`board_meta`/`strict_*`/`pain_points`/`reviews_neck`/`reviews_sleepmask`/`reviews_depilatory`/`reviews_bodylotion`/`expand_tasks.json`（旧「睡眠面膜+颈部护理」品类集或早期采集，当前 8 类不含这两类）。
- **勿用**：`当前综合数据/面部精华液-卖家精灵（实为爽肤水误导出·勿用）.xlsx`——虽带主图列但 ASIN 属爽肤水，不能拿来补精华液主图；精华液 58 款须按指南 9.6.1 重导。`README.md` 已改为「线上 1.1 / 1.2 就绪待发布」。8 套测试 **714 项全过**（1.2 为 248 项）。
