# -*- coding: utf-8 -*-
"""邀请码/用户操作按钮配色：停用=红底白字，启用/恢复=绿底白字。
按行定位替换，避免多层引号转义出错。"""
import io

ROOT = 'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46/'
GREEN_CSS = 'button.ok{background:#087443;color:#fff}'


def patch_formal(path):
    lines = io.open(path, encoding='utf-8').read().split('\n')
    n_css = n_inv = n_usr = 0
    out = []
    for line in lines:
        # 1) 新增绿色按钮类
        if line.strip() == 'button.danger{background:#d92d20;color:#fff}' and n_css == 0:
            out.append(line)
            out.append(GREEN_CSS)
            n_css += 1
            continue
        # 2) 邀请码列表：ghost -> 动态 danger(停用)/ok(启用)
        if 'class="ghost" onclick="toggleInvite(' in line:
            line = line.replace('class="ghost" onclick="toggleInvite(',
                                'class="\'+(r.active?\'danger\':\'ok\')+\'" onclick="toggleInvite(', 1)
            n_inv += 1
        # 3) 用户列表：danger -> 动态 danger(停用)/ok(恢复)
        if 'class="danger" onclick="setUser(' in line:
            line = line.replace('class="danger" onclick="setUser(',
                                'class="\'+(r.status===\'active\'?\'danger\':\'ok\')+\'" onclick="setUser(', 1)
            n_usr += 1
        out.append(line)
    assert n_css == 1, 'CSS 插入次数异常: %d' % n_css
    assert n_inv == 1, '邀请码按钮替换次数异常: %d' % n_inv
    assert n_usr == 1, '用户按钮替换次数异常: %d' % n_usr
    io.open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print('正式版已更新: css=%d invite=%d user=%d' % (n_css, n_inv, n_usr))


def patch_demo(path):
    s = io.open(path, encoding='utf-8').read()
    old_css = 'button.danger{background:#d92d20;color:#fff}'
    assert old_css in s
    s = s.replace(old_css, old_css + '\n' + GREEN_CSS, 1)
    # 演示版静态按钮按文字区分
    s = s.replace('<button class="ghost" type="button">停用</button>',
                  '<button class="danger" type="button">停用</button>')
    s = s.replace('<button class="ghost" type="button">启用</button>',
                  '<button class="ok" type="button">启用</button>')
    s = s.replace('<button class="danger" type="button">恢复</button>',
                  '<button class="ok" type="button">恢复</button>')
    assert 'class="ghost" type="button"' not in s, '演示版仍有 ghost 按钮'
    assert 'class="ok" type="button">恢复' in s, '演示版恢复按钮未变绿'
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('演示版已更新')


patch_formal(ROOT + 'publish/admin.html')
patch_demo(ROOT + 'data/admin-demo.html')
