# -*- coding: utf-8 -*-
"""
版本文件清理器（配合《版本保留规则.md》）
规则：仓库版本文件只保留「最新版本 + 上一个版本」，最多两个；另有被最新版本
引用/共享/依赖的旧版本文件一律保留。
每次 GitHub 仓库版本更新后自动执行，顺序固定：
①检测最新版本必需文件及其依赖关系 → ②据此判断可删历史文件 →
③删除前校验保留清单 → ④删除其余不必要的历史版本文件。
默认 dry-run，只有 --apply 才真正删除（走 git rm）。
不碰线上服务、构建与功能：版本文件之外的一切文件都不动。
"""
import os, re, sys, subprocess

KEEP = 2
# 版本别名：1.9.5 的产物文件名沿用 2.0（源页/发布页/密文/生成器/测试）
# 用户 2026-12-10 拍板对外版本为 1.9.5，2.0 只是内部文件名，二者是同一版本，
# 清理时必须合并为一组，否则会把「上一版 1.9」误判成可删版本。
VERSION_ALIAS = {'2.0': '1.9.5'}
# 依赖扫描的文本类型（功能性引用：页面/脚本/生成器；.md 的历史链接不算运行依赖）
TEXT_EXT = ('.html', '.js', '.py', '.json', '.css', '.txt')

# 版本文件模式：捕获组 1 = 版本号 X.Y；匹配到的文件按版本分组
VERSION_PATTERNS = [
    r'^overseas-selection-(\d+\.\d+(?:\.\d+)?)\.html(?:\.bak-.*)?$',
    r'^tool-guide-(\d+\.\d+(?:\.\d+)?)\.html(?:\.bak-.*)?$',
    r'^README-(\d+\.\d+(?:\.\d+)?)\.md$',
    r'^(\d+\.\d+(?:\.\d+)?)-更新说明\.md$',
    r'^publish/index-(\d+\.\d+(?:\.\d+)?)\.html(?:\.bak-.*)?$',
    r'^publish/tool-guide-(\d+\.\d+(?:\.\d+)?)\.html(?:\.bak-.*)?$',
    r'^data/test_(\d+\.\d+(?:\.\d+)?)\.js(?:\.bak-.*)?$',
    r'^data/generate_secure_app_(\d+\.\d+(?:\.\d+)?)\.py(?:\.bak-.*)?$',
    r'^data/build_(\d+\.\d+(?:\.\d+)?)_.*\.py$',
    r'^data/_blob_(\d+\.\d+(?:\.\d+)?)\.b64(?:\.bak-.*)?$',
    r'^data/image_map_(\d+\.\d+(?:\.\d+)?)\.json$',
    r'^data/index-(\d+\.\d+(?:\.\d+)?)-ready\.html$',
    r'^需求文档-(\d+\.\d+(?:\.\d+)?)\.md$',
    r'^功能优化建议清单-(\d+\.\d+(?:\.\d+)?)\.md$',
    r'^汇报-选品决策系统(\d+\.\d+(?:\.\d+)?)\.html$',
]

# 早期遗留（vNN 系列，早于所有 X.Y 版本），一律视为最早，随旧版清理
LEGACY_PATTERNS = [
    r'^v\d+版本审核报告\.md$',
    r'^data/_v\d+_script\.js$',
    r'^data/index\.html\.bak-v\d+.*$',
]

# 保护清单：即便名字含数字也绝不删除（当前运行/功能所需）
PROTECT = {
    'publish/index.html', 'publish/admin.html',
    'README.md', '上传到GitHub-操作指南.md', 'GitHub仓库文件检阅清单.md',
    '版本保留规则.md', 'upload.bat',
    'data/test_admin_1.1.js', 'data/test_auth_1.1.js',
    'data/test_admin_import.js', 'data/test_cloud_load.js', 'data/test_import_core.js',
    'data/import_core.js', 'data/admin_import_js.txt',
    'data/generate_secure_app_allrefresh.py', 'data/cleanup_versions.py',
}

def ver_key(v):
    return tuple(int(x) for x in v.split('.'))

def scan(root):
    groups, legacy, protected = {}, [], []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', '.workbuddy', 'node_modules', '__pycache__')]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root).replace('\\', '/')
            if rel in PROTECT or rel.startswith('关键词/') or rel.startswith('历史数据/') or rel.startswith('当前综合数据/'):
                protected.append(rel); continue
            hit = False
            for p in VERSION_PATTERNS:
                m = re.match(p, rel)
                if m:
                    ver = VERSION_ALIAS.get(m.group(1), m.group(1))
                    groups.setdefault(ver, []).append(rel); hit = True; break
            if hit: continue
            if any(re.match(p, rel) for p in LEGACY_PATTERNS):
                legacy.append(rel)
    return groups, legacy

def detect_dependencies(root, groups, keep_versions):
    """扫描最新版本文件里的功能性引用，找出被引用/共享/依赖、必须保留的旧版本文件。

    返回 (deps, evidence)：deps 为必须保留的旧版本文件相对路径集合，
    evidence 为 保留文件 -> 引用它的文件 的说明，便于删除前核对。
    """
    file_ver, by_base = {}, {}
    for v, files in groups.items():
        for rel in files:
            file_ver[rel] = v
            by_base.setdefault(os.path.basename(rel), []).append(rel)

    keep_files = set()
    for v in keep_versions:
        keep_files.update(groups.get(v, []))
    # 当前在用的非版本入口/内核也参与扫描（它们常引用共享旧文件）
    scan = set(keep_files)
    for rel in PROTECT:
        if rel.lower().endswith(TEXT_EXT) and os.path.isfile(os.path.join(root, rel)):
            scan.add(rel)

    deps, evidence = set(), {}
    todo = list(scan)
    seen = set()
    while todo:
        rel = todo.pop()
        if rel in seen:
            continue
        seen.add(rel)
        full = os.path.join(root, rel)
        if not os.path.isfile(full) or not rel.lower().endswith(TEXT_EXT):
            continue
        try:
            with open(full, 'r', encoding='utf-8', errors='ignore') as fh:
                text = fh.read()
        except OSError:
            continue
        # 只认真正的运行/构建引用，排除 <code>/注释/说明文字里提到的文件名
        stripped = re.sub(r'<!--.*?-->', '', text, flags=re.S)
        stripped = re.sub(r'<code[^>]*>.*?</code>', '', stripped, flags=re.S)
        stripped = re.sub(r'<pre[^>]*>.*?</pre>', '', stripped, flags=re.S)
        stripped = re.sub(r'(?m)^\s*[#/]{1,2}\s.*$', '', stripped)
        stripped = re.sub(r'/\*.*?\*/', '', stripped, flags=re.S)
        refs = []
        # HTML / JS / CSS 里的资源加载属性与路径字符串
        for m in re.finditer(r'''(?:src|href|data-src|srcset)\s*=\s*["']([^"']+\.(?:html|js|css|json|md))["']''', stripped, re.I):
            refs.append(m.group(1))
        for m in re.finditer(r'''url\(\s*["']?([^"')]+\.(?:html|js|css|json|md))''', stripped, re.I):
            refs.append(m.group(1))
        # Python / JS 里拼接或打开的路径字符串：如 ROOT + 'data/_blob_1.4.b64'
        for m in re.finditer(r'''["']([A-Za-z0-9_./\\-]+\.(?:html|md|js|py|b64|json|css|txt))["']''', stripped):
            refs.append(m.group(1))
        # Markdown 相对链接 [text](path)
        if rel.lower().endswith('.md'):
            for m in re.finditer(r'\]\(([^)]+\.(?:html|md|js|py|b64|json|css|txt))\)', stripped, re.I):
                refs.append(m.group(1))

        for cand in refs:
            cand = cand.replace('\\', '/')
            cand = re.sub(r'^(\./)+', '', cand)
            matches = []
            if cand in file_ver:
                matches.append(cand)
            for f in by_base.get(os.path.basename(cand), []):
                if f not in matches:
                    matches.append(f)
            for f in matches:
                if f in file_ver and file_ver[f] not in keep_versions and f not in deps:
                    deps.add(f)
                    evidence[f] = rel
                    todo.append(f)  # 传递依赖：被保留旧文件引用的更旧文件也要保住
    return deps, evidence

def main():
    apply = '--apply' in sys.argv
    root = '.'
    if '--root' in sys.argv:
        root = sys.argv[sys.argv.index('--root') + 1]
    root = os.path.abspath(root)

    groups, legacy = scan(root)
    versions = sorted(groups.keys(), key=ver_key, reverse=True)
    if not versions:
        print('未识别到版本文件，无需清理。'); return

    # ① 先定版本，再检测最新版本必需文件及其依赖关系
    keep = versions[:KEEP]
    drop_versions = versions[KEEP:]
    deps, evidence = detect_dependencies(root, groups, keep)
    keep_set = set()
    for v in keep:
        keep_set.update(groups[v])
    keep_set.update(deps)

    # ② 据此判断可删文件：被新版本引用/共享/依赖的旧文件一律保留
    to_delete = []
    for v in drop_versions:
        for f in sorted(groups[v]):
            if f in deps:
                continue
            to_delete.append(f)
    to_delete += sorted(legacy)

    # ③ 删除前校验保留清单：待删清单与保留清单不得交叉，保护清单不得出现在待删清单
    conflicts = sorted(set(to_delete) & keep_set)
    protected_in_delete = sorted(set(to_delete) & PROTECT)
    if conflicts or protected_in_delete:
        print('!! 保留清单校验失败，拒绝删除：')
        for f in conflicts:
            print('  与保留清单冲突:', f)
        for f in protected_in_delete:
            print('  命中保护清单:', f)
        sys.exit(1)

    print('== 版本保留规则检查 ==')
    print('版本别名: 2.0 -> 1.9.5（同一版本，仅产物文件名沿用 2.0）')
    print('检测到的版本:', ', '.join(versions))
    print('保留版本:', ', '.join(sorted(keep, key=ver_key)) + f'（共 {len(keep)} 个）')
    print('删除版本:', ', '.join(sorted(drop_versions, key=ver_key)) if drop_versions else '（无）')
    print(f'依赖检测保留的旧版本文件 {len(deps)} 个:')
    for f in sorted(deps):
        print('  +', f, '(被', evidence[f], '引用)')
    print(f'保留清单校验: PASS（保留 {len(keep_set)} 个版本文件 + {len(PROTECT)} 个保护文件，与待删清单无冲突）')
    print(f'待删除文件 {len(to_delete)} 个:')
    for f in to_delete:
        print('  -', f)

    if not apply:
        print('\n[dry-run] 未删除任何文件。确认无误后加 --apply 执行。')
        return

    in_git = os.path.isdir(os.path.join(root, '.git'))
    done, failed = 0, []
    for rel in to_delete:
        full = os.path.join(root, rel)
        if not os.path.exists(full):
            continue
        if in_git:
            r = subprocess.run(['git', 'rm', '-f', '--', rel], cwd=root, capture_output=True, text=True)
            if r.returncode != 0:
                # 被 .gitignore 忽略、从未入库的文件 git rm 会失败，用普通删除兜底
                ig = subprocess.run(['git', 'check-ignore', '-q', '--', rel], cwd=root)
                if ig.returncode == 0:
                    os.remove(full)
                else:
                    failed.append((rel, r.stderr.strip())); continue
        else:
            os.remove(full)
        done += 1
    print(f'\n已删除 {done} 个文件。')
    if failed:
        print('删除失败:')
        for f, e in failed:
            print('  -', f, e)
        sys.exit(1)

if __name__ == '__main__':
    main()
