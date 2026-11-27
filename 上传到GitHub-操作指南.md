# 上传 v16 到 GitHub 私有仓库 — 操作指南

目标仓库：`https://github.com/xiaocao907/skincare-selection-tool`

## 一、已经准备好的部分（你无需再做）

| 项目 | 状态 |
| --- | --- |
| 本地 Git 仓库 | 已初始化在 `C:\Users\cg003\WorkBuddy\2026-11-23-13-36-46` |
| 当前分支 | `main` |
| 本地提交 | `f710dbf` — v16: 邀请码分享注册链接、单次使用、注册页自动填码 |
| 待上传文件 | 229 个（含 `publish/`、源看板、数据、构建脚本、测试套件、`v16-更新说明.md`） |
| 远程仓库地址 | `origin` 已指向目标仓库 |
| 忽略规则 | `.gitignore` 已排除 `.workbuddy/`、旧 zip、缓存、临时文件 |

**你只需要执行"推送"这一步**，把本地提交发送到 GitHub。

---

## 二、方案 A：本地终端推送（推荐，约 2 分钟）

这是最省事的方式，一条命令搞定全部 229 个文件，包含大文件（卖家精灵 Excel 数据共约 38MB）。

### 步骤 1：打开终端

按 `Win + R`，输入 `powershell`，回车。或者在开始菜单搜索"PowerShell"/"Git Bash"并打开。

### 步骤 2：进入项目目录

复制下面这行，粘贴到终端，回车：

```powershell
cd "C:\Users\cg003\WorkBuddy\2026-11-23-13-36-46"
```

### 步骤 3：执行推送

> **重要**：你的 PowerShell 里没有安装 `git` 命令（直接输 `git` 会报"无法将 git 识别为 cmdlet"）。WorkBuddy 自带了 Git，用下面的**完整路径**调用即可。

先在 PowerShell 里设置一次别名（当前窗口有效）：

```powershell
$git = "C:\Users\cg003\.workbuddy\binaries\PortableGit\versions\1.3.0\cmd\git.exe"
```

然后执行推送：

```powershell
& $git push -u origin main
```

由于你本机已经登录 GitHub（凭据管理器中存有 `xiaocao907` 的凭据），Git 会自动使用本地凭据，一般**不需要手动输入账号密码**。看到类似下面的输出就成功了：

```
Enumerating objects: ...
Writing objects: 100% (...)
To https://github.com/xiaocao907/skincare-selection-tool.git
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

### 步骤 4：验证

打开 `https://github.com/xiaocao907/skincare-selection-tool`，刷新页面，应该能看到全部文件，以及 `v16-更新说明.md`。

---

## 三、方案 A 的常见问题处理

### 问题 1：提示 `rejected` / `non-fast-forward`

说明仓库创建时自带了一个初始 README，远程比本地多一个提交。依次执行：

```powershell
& $git pull origin main --allow-unrelated-histories --no-rebase --no-edit
```

然后再推送：

```powershell
& $git push -u origin main
```

**如果提示 `fatal: Need to specify how to reconcile divergent branches`**：这是 Git 2.55 要求明确指定合并策略。若已看到 `* [new branch] main -> origin/main`（远程内容已下载），可跳过 pull，直接合并再推送：

```powershell
& $git merge origin/main --allow-unrelated-histories --no-edit
& $git push -u origin main
```

### 问题 2：提示认证失败 / `Authentication failed`

说明本地凭据没被自动使用。用 Personal Access Token（PAT）代替密码：

1. 打开 `https://github.com/settings/tokens`
2. 点 **Generate new token (classic)**
3. 勾选 `repo` 权限（只需这一项），生成后复制 token
4. 重新执行推送，提示输入用户名时填 `xiaocao907`，提示输入密码时**粘贴 token**（不是 GitHub 登录密码）

### 问题 3：提示网络错误 / 连接超时 / `Failed to connect`

如果本机开了代理且 Git 不走代理，可尝试显式指定（把端口换成你本机实际代理端口）：

```powershell
& $git -c http.proxy=http://127.0.0.1:54653 push -u origin main
```

或者关闭代理后再推：

```powershell
& $git -c http.proxy= -c https.proxy= push -u origin main
```

### 问题 4：提示 `fatal: remote origin already exists`

说明远程已配置，忽略此提示，直接执行步骤 3 即可。

---

## 四、方案 B：GitHub 网页手动上传（不用命令行）

如果完全不想用终端，可以用网页上传。**局限**：GitHub 网页单次上传有文件数量限制，229 个文件需要分批；网页端对大文件（>50MB）支持也不稳定。因此本方案只适合上传核心交付物，**不建议**用它传完整数据。

### 步骤 1：打开仓库

浏览器打开 `https://github.com/xiaocao907/skincare-selection-tool`，确保已登录 `xiaocao907` 账号。

### 步骤 2：进入上传界面

点击页面上的 **Add file** → **Upload files**。

### 步骤 3：选择文件

把下面这些**核心文件/文件夹**拖进上传区域（可以一次多选）：

```
publish/                    （3 个文件：index.html、admin.html、tool-guide-v16.html）
overseas-selection-v16.html （源看板）
v16-更新说明.md             （本次更新说明）
```

如果要上传全部文件，就到项目目录 `C:\Users\cg003\WorkBuddy\2026-11-23-13-36-46`，把里面的 `publish/`、`data/`、`关键词/`、`历史数据/`、`当前综合数据/` 这几个文件夹以及根目录下的 `.html`、`.md`、`.txt` 文件拖进去（**不要**拖 `.git`、`.workbuddy`、`.zip`）。文件多，建议分 3～4 批。

### 步骤 4：提交

滚动到页面底部，填写提交信息（例如 `v16 完整文件`），点击 **Commit changes**。

### 步骤 5：验证

刷新仓库页面，确认文件都出现了。

---

## 五、两套方案对比

| 对比项 | 方案 A：终端推送 | 方案 B：网页上传 |
| --- | --- | --- |
| 操作量 | 一条命令 | 需分批拖拽，多次提交 |
| 完整文件 | 一次全部上传 | 受数量/大小限制，建议分批 |
| 大文件（Excel 数据） | 支持 | 不稳定 |
| 需要命令行 | 是 | 否 |
| 推荐度 | ★★★★★ | ★★☆ |

**建议优先用方案 A**。本地仓库已经完全准备好，方案 A 只需一条命令，且能一次上传全部 229 个文件。

---

## 六、上传完成后

告诉我一声，我可以通过 GitHub 接口帮你核对仓库里的文件是否齐全、提交信息是否正确。
