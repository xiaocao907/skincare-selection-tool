# -*- coding: utf-8 -*-
"""
版本文件清理器（配合《版本保留规则.md》）
规则：仓库版本文件只保留「最新版本 + 上一个版本」，最多两个；每次同步新版本后运行，
超过两个则删除最早版本的版本文件。默认 dry-run，只有 --apply 才真正删除（走 git rm）。
不碰线上服务、构建与功能：版本文件之外的一切文件都不动。
"""
import os, re, sys, subprocess

KEEP = 2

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
                    groups.setdefault(m.group(1), []).append(rel); hit = True; break
            if hit: continue
            if any(re.match(p, rel) for p in LEGACY_PATTERNS):
                legacy.append(rel)
    return groups, legacy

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

    keep = versions[:KEEP]
    drop_versions = versions[KEEP:]
    to_delete = []
    for v in drop_versions:
        to_delete += sorted(groups[v])
    to_delete += sorted(legacy)

    print('== 版本保留规则检查 ==')
    print('检测到的版本:', ', '.join(versions))
    print('保留:', ', '.join(sorted(keep, key=ver_key)) + f'（共 {KEEP} 个）')
    print('删除版本:', ', '.join(sorted(drop_versions, key=ver_key)) if drop_versions else '（无）')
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
