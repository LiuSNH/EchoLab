"""Presentation helpers for opt-in ten-topic experiments."""
from html import escape
from rednote import TOPICS, interest_profile

COLORS = ['#4374d1','#ac4799','#008976','#774bcc','#d35722','#a2790a',
          '#40606e','#c12b51','#587c29','#73708f']


def preview(book):
    profile = interest_profile(book)
    if not profile:
        return '''<div class="bridge" id="personal"><h2>我的小红书兴趣画像</h2>
        <p>导入 CSV 或在收藏、点赞、浏览记录中添加至少一条记录。发现页只表示曝光，不参与兴趣计算。</p></div>'''
    top = profile['top']
    groups = profile['groups']
    counts = '　'.join(f'{s} {g["n"]}' for s, g in groups)
    cards = ''
    for i in sorted(range(len(TOPICS)), key=lambda i: -profile['shares'][i]):
        p = profile['shares'][i]
        w = profile['weights'][i]
        cards += f'''<div class="pcard"><b>{TOPICS[i]}</b><strong>{p:.1%}</strong>
        <div><i style="width:{100*p}%;background:{COLORS[i]}"></i></div>
        <small>权重 {w:.2f}　起始概率 {w/sum(profile["weights"]):.1%}</small></div>'''
    return f'''<div class="bridge" id="personal"><div class="spread"><div><div class="eyebrow">个人兴趣画像 · {profile["total"]} 条行为记录</div>
    <h2>按来源平均后，「{TOPICS[top]}」占比最高（{profile["shares"][top]:.1%}）</h2></div>
    <form method="post" action="/run">
    <input type="hidden" name="v" value="{book.version}">
    <input type="hidden" name="source" value="rednote">
    <input type="hidden" name="favorite" value="{top}">
    <input type="hidden" name="steps" value="300"><input type="hidden" name="rate" value="30">
    <input type="hidden" name="seed" value="42"><input type="hidden" name="repeats" value="20">
    <button class="primary">用我的画像运行对照实验 →</button></form></div>
    <p>{counts}　·　发现页不计入。每个使用的来源各占 1/{len(groups)}。</p>
    <div class="pgrid">{cards}</div>
    <p>默认偏好「{TOPICS[top]}」可改。探索 30%，每组 300 轮，种子 42–61。实验只使用汇总权重，不改动原始记录。</p>
    <details><summary>占比、权重和概率有什么区别？</summary>
    <p>先算每类在各来源内的比例，再平均非空来源。每类先给 1 票，另外 10 票按平均占比分配。权重 = 1 + 10 × 占比。起始概率为兴趣推荐的权重占比。均匀探索会再混入每类 10% 的抽样机会。</p>
    <p>每条记录可能与其他来源重叠，少量样本也可能造成偏差。占比并列时默认选择目录中靠前的类别。画像只描述本次样本。导出的结果含推算权重，请留意隐私。</p></details></div>'''


def options(names, source, book):
    profile = interest_profile(book) if book is not None else None
    choices = [('equal','等权起点 · 六类'),('live','推荐体验画像 · 六类'),
               ('rednote','小红书画像 · 十类'),('equal10','等权对照 · 十类')]
    opts = ''.join(f'<option value="{key}" {"selected" if source==key else ""} '
                   f'{"disabled" if key=="rednote" and not profile else ""}>{title}</option>'
                   for key, title in choices)
    hint = ('在小红书观察页添加收藏、点赞或浏览后可用。' if not profile else
            f'小红书画像取自 {profile["total"]} 条行为记录。选择「等权对照 · 十类」并保持偏好和参数不变，即可单独比较起点。')
    return f'''<select name="source" id="startSource" data-six="{escape(",".join(names))}"
    data-ten="{",".join(TOPICS)}" data-top="{profile["top"] if profile else 0}">{opts}</select>
    <input type="hidden" name="v" value="{book.version if book else 0}">''', hint


def origin(r):
    if 'origin' not in r:
        return ''
    desc = '小红书画像' if r['origin']=='rednote' else '十类等权对照'
    weights = [float(w) for w in r['start'].split()]
    values = '　'.join(f'{t} {w/sum(weights):.1%}' for t,w in zip(TOPICS, weights))
    return f'''<div class="hint"><div><b>{desc} · 兴趣推荐的起始概率</b><br>{values}<br>
    <small>起点只影响兴趣与混合策略。随机推荐始终均匀。模拟偏好「{TOPICS[r["favorite"]]}」只决定点赞概率。</small></div></div>'''


def contrast(rows):
    if not rows or rows[0].get('origin') != 'rednote':
        return ''
    from model import summary
    actual = summary(rows)
    baseline = rows[0]['equal_scores'].split()
    cards = ''
    for j, title in enumerate(['随机推荐', '兴趣推荐', '混合探索']):
        old, new = float(baseline[j]), actual[j][1]
        cards += f'<div class="pcard"><b>{title}</b><strong>{new-old:+.2f} 分</strong><br>{old:.2f} → {new:.2f}</div>'
    return f'''<div class="bridge"><h2>只换起始画像，集中度变多少？</h2>
    <p>十类等权 → 小红书画像。两组初始总权重均约 20，偏好、轮数、种子和探索比例相同。</p>
    <div class="pgrid">{cards}</div><p>随机推荐忽略权重，所以两次完全相同。差值按未四舍五入的均值计算。</p></div>'''
