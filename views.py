import bridge
from rednote import TOPICS
"""The learning experience. All measured values come from the Python model."""
from collections import Counter
from html import escape as esc
from pathlib import Path
from model import probabilities, concentration, summary, paired_comparison, feedback_effect
from posters import poster
from exports import profile, chart

WEB = Path(__file__).parent/'web'
LABELS = dict(Science='科学', Music='音乐', Travel='旅行', Design='设计', Sport='运动', Food='美食')
PALETTE = bridge.COLORS
POLICY = ['随机推荐','兴趣推荐','混合探索']
ACTIONS = {'like':'喜欢','skip':'跳过','less':'少看'}
ICONS = {
    'like':'M20 5a5.5 5.5 0 0 0-8 0A5.5 5.5 0 0 0 4 13l8 8 8-8a5.5 5.5 0 0 0 0-8Z',
    'less':'M4 12a8 8 0 1 1 16 0 8 8 0 1 1-16 0M8 12h8',
    'skip':'M5 5l11 7-11 7zM19 5v14',
    'help':'M3 12a9 9 0 1 1 18 0 9 9 0 1 1-18 0M9 9a3 3 0 1 1 5 2l-2 2v1M12 17h.01',
    'undo':'M3 10l5-5M3 10l5 5M3 10h10a6 6 0 0 1 0 12',
    'save':'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
    'reset':'M3 4v6h6M3 10a9 9 0 1 1 1 7',
    'spark':'M12 2l2.3 7.7L22 12l-7.7 2.3L12 22l-2.3-7.7L2 12l7.7-2.3z',
    'Science':'M8 3h8M10 3v6L4 19q-1 2 2 2h12q3 0 2-2L14 9V3M8 14h8',
    'Music':'M9 17V5L20 3v12M9 17a3 3 0 1 1-6 0 3 3 0 1 1 6 0M20 15a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
    'Travel':'M2 19L9 5l5 9 3-5 5 10H2M7 10l2 2 2-2',
    'Design':'M4 20l3-10 10-7 4 4-7 10zM4 20l7-7M16 5l3 3M10 12a1 1 0 1 1 2 0 1 1 0 1 1-2 0',
    'Sport':'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M5 6q8 6 0 12M19 6q-8 6 0 12M3 12h18M12 3v18',
    'Food':'M4 3v6q3 4 6 0V3M7 3v18M18 3q-5 3-4 11h4M18 3v18',
}
def icon(key):
    return f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="{ICONS.get(key,ICONS["spark"])}"/></svg>'


def label(name):
    return esc(LABELS.get(name,name))


def color(i):
    return PALETTE[i%len(PALETTE)]


def page(body, current='/', offline=False):
    css=(WEB/'style.css').read_text(encoding='utf8')
    script='' if offline else (WEB/'app.js').read_text(encoding='utf8')
    if current == '/rednote':
        css += (WEB/'rednote.css').read_text(encoding='utf8')
        script += '\n' + (WEB/'rednote.js').read_text(encoding='utf8')
    nav=''.join(f'<a href="{url}" class="{"active" if current==url else ""}">{title}</a>'
                for url,title in [('/','推荐体验'),('/lab','对照实验'),('/report','学习报告'),('/rednote','小红书观察')])
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>EchoLab · 推荐算法体验室</title><style>{css}</style></head>
    <body class="{"offline" if offline else ""}"><header><div class="wrap top">
    <strong class="logo"><svg width="36" height="36" viewBox="0 0 36 36"><rect width="36" height="36" rx="11" fill="#5c40d8"/>
    <path d="M9 19v-2M14 24V12M19 28V8M24 23V13M29 19v-2" stroke="white" stroke-width="2.7" stroke-linecap="round"/></svg>EchoLab</strong>
    <nav>{nav}</nav><button class="plain" data-dialog="guide">{icon("help")}课堂指南</button></div></header>
    <main class="wrap">{body}</main><footer class="wrap">EchoLab　 ·　数字素养课堂　<span>本机运行　/　自选画像起点　/　无外部追踪</span></footer>
    <dialog id="guide"><form method="dialog"><button aria-label="关闭" class="close">×</button></form>
    <div class="eyebrow">课堂指南</div><h2>为什么我总刷到同一类内容？</h2>
    <p>适合经常浏览个性化信息流的大学生。教师可以让同学先做预测，再用同一组条件检验猜想。</p>
    <ol><li><b>体验</b>　点一次喜欢。概率最高的类别会立刻再次出现吗？</li>
    <li><b>比较</b>　用相同起点运行 0%、30% 和 100% 探索。观察集中度和点赞率。</li>
    <li><b>解释</b>　到学习报告完成三道题，解释为什么集中度高不能证明一个人观点封闭。</li><li><b>观察</b>　到小红书观察页，分开记录你刷到和你收藏的笔记。只记类别，结束前保存 CSV。</li></ol>
    <p>学习目标是读懂概率、区分偏好与曝光、说出增加多样性的代价。真实平台的规则和用户反应会不同。</p>
    <a class="button" href="/">开始体验</a></dialog><script>{script}</script></body></html>'''


def feedback(feed,names,rate):
    effect=feedback_effect(feed,rate/100)
    if not effect:
        return '短视频越刷越像，和点赞有什么关系？先猜猜点「喜欢」后，同类内容的概率会增加多少。'
    i=effect['index']
    change=(effect['after']-effect['before'])*100
    desc=f'变化 {change:+.1f} 个百分点' if abs(change)>.001 else '概率没有改变'
    extra=f'。当前探索设置下为 {effect["now"]:.1%}' if effect['previous']!=rate/100 else ''
    return f'上次对<b>{label(names[i])}</b>点了「{ACTIONS[effect["action"]]}」。该类权重 {effect["old_weight"]} → {feed.weights[i]}，推荐概率 <b>{effect["before"]:.1%} → {effect["after"]:.1%}</b>，{desc}{extra}。'


def feed_page(feed,data,rate,version,prediction=None):
    names=list(data)
    i,p=feed.preview(rate/100)
    topic=names[i]
    idx=sum(j==i for j,*_ in feed.history)
    title=esc(data[topic][idx%len(data[topic])])
    n=len(feed.history)
    predicted=probabilities(feed.weights,'Explore',rate/100)
    shown=[x[0] for x in feed.history[-50:]]
    freq=Counter(shown)
    old=feedback_effect(feed,rate/100)
    bars=''
    for j,(name,q) in enumerate(zip(names,predicted)):
        delta=''
        if old and old['index']==j and old['previous']==rate/100:
            diff=(q-old['before'])*100
            if abs(diff)>.001:
                delta=f'<em>{diff:+.1f}</em>'
        bars+=f'''<div class="bar" style="--color:{color(j)}" data-weight="{feed.weights[j]}" data-observed="{freq[j]/max(1,len(shown))}">
        <span>{icon(name)}{label(name)}</span><div class="track"><i style="width:{100*q:.4f}%"></i></div><b>{q:.1%}</b>{delta}</div>'''
    choices=''.join(f'<button name="action" value="{a}" class="{"primary" if a=="like" else "light"}">{icon(a)}{txt}</button>' for a,txt in ACTIONS.items())
    if not n:
        insight = f"""<div class="prediction"><strong>先猜一猜</strong>　点「喜欢」后，下一条一定还是{label(topic)}吗？
        <div class="inline"><label><input type="radio" name="prediction" form="rateCard" value="yes">一定是</label>
        <label><input type="radio" name="prediction" form="rateCard" value="maybe">不一定</label></div></div>"""
    else:
        insight = feedback(feed,names,rate)
        if n==1 and prediction and old['action']=='like':
            insight += (' 猜对了！' if prediction=='maybe' else ' 再看一次：') + '即使概率上升，也不保证再次抽中。'
    log=''.join(f'<span class="tag" style="--color:{color(j)}">{label(names[j])} · {ACTIONS[a]}</span>' for j,a,*_ in feed.history[-8:]) or '还没有反馈。试着点一次喜欢、跳过或少看。'
    undo=f'<form action="/undo" method="post"><input type="hidden" name="v" value="{version}"><button class="plain">{icon("undo")}撤销上次</button></form>' if n else ''
    viewtab='<button type="button" data-mode="seen">已看分布</button>' if n else '<button type="button" disabled title="请先评价一条内容">已看分布</button>'
    return page(f'''
    <div class="intro"><div><div class="eyebrow">大学生数字素养实验室</div>
    <h1>一次点赞，下一条会变吗？</h1>
    <p>给常刷短视频的大学生：亲手改变推荐概率，比较内容多样性，带走一份学习报告。</p></div>
    <div class="inline">{undo}<button class="plain" data-dialog="reset">{icon("reset")}重新开始</button></div></div>
    <div class="split"><section class="panel story">
    {poster(topic,idx)}<div class="storybody">
    <div class="spread"><span class="topic" style="--color:{color(i)}">{icon(topic)} {label(topic)} · {esc(topic)}</span><span class="meta">第 {n+1} 条 · 模拟内容</span></div>
    <h2>{title}</h2><p class="muted">这次抽中「{label(topic)}」的概率为 <strong>{p:.1%}</strong>。试试下方的反馈按钮。</p>
    <form id="rateCard" class="actions" action="/act" method="post"><input type="hidden" name="v" value="{version}">{choices}</form>
    </div></section>
    <section class="panel stats">
    <div class="spread"><h2>你的推荐画像</h2><div class="switch"><button type="button" class="on" data-mode="next">下条概率</button>{viewtab}</div></div>
    <p class="muted" id="chartHint">每一行表示下一条抽中该类别的机会。</p>
    <div id="bars">{bars}</div>
    <div class="hint" aria-live="polite">{icon("spark")}<div>{insight}</div></div>
    </section></div>
    <section class="panel control"><div class="spread"><h2>给新内容一点机会</h2><a href="/lab" class="button">对比三种推荐策略</a></div>
    <form method="post" action="/rate" id="mixForm"><label for="mix">均匀探索比例　<output id="percent">{rate}%</output></label>
    <input id="mix" type="range" name="rate" min="0" max="100" value="{rate}"><button class="light">应用到信息流</button></form>
    <p id="mixHint">拖动滑块预览概率，点击应用后改变抽样规则。100% 表示各类别机会均等。</p>
    <details><summary>最近反馈与计算方式（累计 {n} 条）</summary><div class="history">{log}</div>
    <p>喜欢 +3，少看 −2，权重最低为 1。跳过不改权重。下条概率 = (1 − 探索比例) × 类别权重 / 总权重 + 探索比例 / 类别数。图中增减值单位为百分点。已看分布只统计最近最多 50 条已反馈的内容。</p>
    <a href="/profile.svg">{icon("save")}下载画像 SVG</a></details></section>
    <dialog id="reset"><form method="dialog"><button class="close" aria-label="取消">×</button></form><h2>清空本机学习记录？</h2><p>本机会清除反馈、上次实验和答题结果。需要保留的内容请先导出。</p><form method="post" action="/reset"><button class="primary">确认清空</button></form></dialog>''')


def explanation(rows):
    drop,like,wins,total=paired_comparison(rows)
    rate=rows[0]['rate']
    a='没有变化' if abs(drop)<.005 else f'{"降低" if drop>0 else "升高"} {abs(drop):.2f} 分'
    b='没有变化' if abs(like)<.005 else f'{"下降" if like<0 else "上升"} {abs(like):.2f} 个百分点'
    return f'与兴趣推荐相比，探索 {rate:.0%} 时，平均集中度<b>{a}</b>，模拟点赞率<b>{b}</b>。{total} 组实验里有 {wins} 组的集中度降低。'


def results(names,rows):
    one=rows[0]
    sums=summary(rows)
    header=''.join(f'<span style="--color:{color(i)}"><i></i>{label(x)}</span>' for i,x in enumerate(names))
    lines=''
    for i,(key,avg,sd,likes,cover) in enumerate(sums):
        group=rows[i::3]
        counts=[sum(r['counts'][k] for r in group) for k in range(len(names))]
        stack=''
        for j,num in enumerate(counts):
            share=num/sum(counts)
            stack+=f'<i style="background:{color(j)};width:{share*100}%" title="{label(names[j])} {share:.1%}">{f"{share:.0%}" if share>=.115 else ""}</i>'
        lines+=f'''<div class="compare"><strong>{POLICY[i]}</strong><div class="stack">{stack}</div>
        <b>{avg:.2f}</b><b>{likes:.2f}%</b></div>'''
    params=f'偏好 {label(names[one["favorite"]])}　·　每次 {one["steps"]} 轮　·　种子 {one["seed"]}–{one["seed"]+len(rows)//3-1}　·　{"十类实验" if "origin" in one else "起始权重 " + one["start"]}'
    return f'''<section class="panel control results"><div class="spread"><h2>三种策略，分别看到了什么？</h2>
    <div class="inline links"><a href="/results.csv">{icon("save")} CSV 数据</a><a href="/chart.svg">{icon("save")} SVG 图表</a></div></div>
    <p class="muted">{params}</p><div class="legend">{header}</div>
    <div class="compare axes"><span>推荐策略</span><span>全部轮次的内容占比</span><span>平均集中度</span><span>模拟点赞率</span></div>{lines}
    <div class="hint">{icon('spark')}<div>{explanation(rows)}</div></div>
    <p class="fine">色条越偏向一种颜色，曝光越集中。0 分表示各类别均匀，100 分表示只出现一类。表格先计算每次完整运行的集中度，再取均值。</p></section>'''


def replay_panel(names, rows):
    """Render the actual early draws from the first paired seed, never a fresh sample."""
    tracks = [r['first_topics'] for r in rows[:3]]
    length = len(tracks[0])
    first = next((i for i, group in enumerate(zip(*tracks)) if len(set(group))>1), None)
    selected = first if first is not None else length-1
    info = (f'第 {first+1} 轮首次出现不同结果。' if first is not None else
            f'前 {length} 轮三种结果恰好一致。')
    lanes=''
    for name,track in zip(POLICY,tracks):
        cells=''.join(f'<span class="tile {"chosen" if t==selected else ""}" style="--hue:{color(k)}" title="第 {t+1} 轮 · {label(names[k])}" data-name="{label(names[k])}">{names[k][0] if names[k] in TOPICS else icon(names[k])}</span>' for t,k in enumerate(track))
        lanes+=f'<div class="lane"><strong>{name}</strong><div class="strip">{cells}</div><b>{label(names[track[selected]])}</b></div>'
    return f'''<section class="control panel replay">
    <div class="spread"><h2>从哪一条开始，推荐变得不同？</h2><span class="meta">首组回放 · 种子 {rows[0]["seed"]}</span></div>
    <p>{info}每格是一条实际模拟曝光。三行按轮次对齐，颜色标记主题。拖动滑块逐列比较。</p>
    <div class="lanes">{lanes}</div>
    <div class="scrub"><label for="round">第 <output id="cursor">{selected+1}</output> / {length} 轮</label>
    <input id="round" min="1" max="{length}" value="{selected+1}" type="range">
    <button type="button" id="first" class="light" data-jump="{selected+1}">{"首次分歧" if first is not None else "最后一轮"}</button></div>
    <p class="fine" id="clue" aria-live="polite">每轮抽到的随机数相同，但类别概率不同，结果就可能分开。兴趣推荐还会通过点赞继续改变权重。</p></section>'''


def lab_page(names,rows,source,book=None):
    selector, hint = bridge.options([label(x) for x in names], source, book)
    if 'origin' in rows[0]:
        names = TOPICS
    r=rows[0]
    opts=''.join(f'<option value="{i}" {"selected" if i==r["favorite"] else ""}>{label(n)}</option>' for i,n in enumerate(names))
    fields=''.join(f'<label>{s}<input required type="number" name="{k}" min="{a}" max="{b}" value="{v}"></label>'
        for s,k,a,b,v in [('每组轮数','steps',10,1000,r['steps']),('起始种子','seed',0,999999,r['seed']),('重复次数','repeats',2,30,len(rows)//3)])
    return page(f'''<div class="intro"><div><div class="eyebrow">对照实验</div><h1>多看一些新内容，代价是什么？</h1>
    <p>让同一位模拟读者体验三种推荐规则，比较内容分布和点赞率。实验不改变你的个人记录。</p></div>
    <a class="button" href="/report">查看学习报告</a></div>
    <section class="panel control"><form method="post" action="/run" id="run">
    <div class="runline"><label for="rate">探索比例　<output id="rateVal">{r["rate"]:.0%}</output></label>
    <input type="range" name="rate" id="rate" min="0" max="100" value="{round(r["rate"]*100)}">
    <div class="inline">{''.join(f'<button class="light preset" type="button" data-rate="{k}">{k}%</button>' for k in (0,30,100))}</div>
    <button class="primary" id="simulate">运行对照实验</button></div>
    <div class="fields"><label>起始画像{selector}</label>
    <label>模拟偏好<select name="favorite">{opts}</select></label>{fields}</div>
    <p class="fine"><a href="/rednote#personal">查看兴趣画像</a>　{hint}</p><p class="fine">实验假设：偏好类别点赞概率 85%，其他类别 12%。三种策略每轮共用同一对随机数。<b id="pending">下方显示已运行的结果。</b></p></form></section>
    {bridge.origin(r)}{results(names,rows)}{bridge.contrast(rows)}{replay_panel(names,rows)}
    <section class="panel control"><h2>集中度怎样随时间变化？</h2>
    <p>折线只看第一组，每 10 轮及最后一轮取最近至多 50 条。下表展示所有组的整轮统计。探索率为 0% 或 100% 时，两条曲线会重合。</p>
    <div class="scroll">{chart(rows)}</div><details><summary>为什么要同时看集中度和点赞率？</summary>
    <p>遇到偏好的内容时，模拟用户更常点赞。增加均匀探索可能使内容分布更均衡，也可能减少点赞。观察你选中的参数，哪项指标更重要？没有预先规定的最佳比例。</p>
    <p>先按类别占比计算信息熵 H = −Σ pᵢ log₂ pᵢ，再用 100 × (1 − H / log₂ K) 代表集中度。K 为目录全部类别数。SD 表示跨种子的样本标准差。多种类别都出现过，仍可能高度集中。</p></details></section>''','/lab')

QUIZ = [
    ('为什么给设计点了喜欢，下一条仍可能是科学？',
     ('点赞会锁定下一条内容','点赞改变抽中的机会，结果仍由抽样决定','不同类别的权重永远相同'),1,
     '权重增加不等于必然出现。像抽签一样，别的类别也有机会被抽中。'),
    ('把探索比例调到 100%，会发生什么？',
     ('每类抽中概率相同，实际次数可能不同','每一轮循环都必定遍历所有类别','所有内容都来自陌生类别'),0,
     '均匀抽样只保证每次机会相等。短期内，某类内容仍可能连续出现。'),
    ('只给一条内容做过反馈，集中度就达到 100 分。能得出什么结论？',
     ('我的观点已经封闭','平台一定在操纵我的选择','目前样本只覆盖一类，还需要更多观察'),2,
     '这个分数衡量题材分布。单个样本就能拿到 100 分，不能用来诊断真实用户的观点。'),
]


def report_page(names,feed,rows,answers=None,offline=False,prediction=None):
    recent=[x[0] for x in feed.history[-50:]]
    counts=Counter(recent)
    total=len(recent)
    story='<p>还没有个人反馈。可以先在推荐体验中操作几次，观察概率变化。</p>'
    if total:
        dominant,amount=counts.most_common(1)[0]
        story=f'''<p>最近 {total} 条已反馈内容覆盖了 <b>{len(counts)} / {len(names)} 类</b>。其中「{label(names[dominant])}」占 {amount/total:.1%}，集中度为 <b>{concentration(recent,len(names)):.1f} 分</b>。</p>
        <div class="ribbon">{"".join(f'<i title="{label(names[j])}" style="background:{color(j)}"></i>' for j in recent)}</div>
        <p class="fine">从左到右是你的反馈顺序，每格一条。样本很少时，即使均匀抽样也可能得到高分。</p>'''
    if total:
        story+='<div class="legend">'+''.join(f'<span style="--color:{color(i)}"><i></i>{label(n)} {counts[i]} 条</span>' for i,n in enumerate(names))+'</div>'
    if prediction:
        choice='一定是' if prediction=='yes' else '不一定'
        story+=f'<p><b>初次预测</b>　你选择了「{choice}」。点赞后仍有其他类别的机会。试着向同学解释，概率和实际出现次数有什么区别。</p>'
    if rows:
        r=rows[0]
        run_names = TOPICS if 'origin' in r else names
        story += bridge.origin(r) + bridge.contrast(rows)
        story+=f'<p>最近实验以「{label(run_names[r["favorite"]])}」为模拟偏好，每组 {r["steps"]} 轮，起始权重为 {r["start"]}。{explanation(rows)}</p>'
    else:
        story+='<p>还没有对照实验记录。你可以先做下面的判断题。</p>'
    if not offline:
        story+='<div class="inline"><a href="/">继续体验</a><a href="/lab">打开对照实验</a></div>'
    if rows:
        sums=summary(rows)
        story+='<div class="mini">'+''.join(f'<div><strong>{POLICY[j]}</strong><div class="track"><i style="background:{["#4879dc","#d95933","#139782"][j]};width:{s[1]}%"></i></div><b>{s[1]:.2f} 分</b></div>' for j,s in enumerate(sums))+'</div>'
        story+='<p class="fine">平均集中度按整轮计算，满分 100。分数越低，内容分布越均匀。模拟偏好类与其他类的点赞概率分别设为 85% 和 12%。</p>'
    grade='' 
    quiz=''
    if answers is not None:
        score=sum(a==q[2] for a,q in zip(answers,QUIZ))
        grade=f'<div class="grade">答对 {score} / 3 题</div>'
    for i,(q,options,key,why) in enumerate(QUIZ):
        if offline and answers is None:
            continue
        quiz+=f'<fieldset><legend>{i+1}. {q}</legend>'
        for j,option in enumerate(options):
            selected=answers is not None and answers[i]==j
            if not offline:
                quiz+=f'<label class="option"><input type="radio" required name="q{i}" value="{j}" {"checked" if selected else ""}> {option}</label>'
        if answers is not None:
            correct=key==answers[i]
            quiz+=f'<p class="{"good" if correct else "wrong"}">{"答对了" if correct else "再想一想"}　你选择了「{options[answers[i]]}」</p><p>正确理解：{options[key]}。{why}</p>'
        quiz+='</fieldset>'
    test=f'<section class="panel control"><div class="spread"><h2>你能解释推荐结果了吗？</h2>{grade}</div><form method="post" action="/quiz">{quiz}<button class="primary">{"重新检查答案" if answers is not None else "查看答案与解析"}</button></form></section>' if quiz else ''
    if answers is not None:
        todo = ["回到推荐体验，对比「下条概率」和「已看分布」。","到对照实验尝试 100% 探索，查看各类实际次数是否相等。","尝试多评价几条内容，再解释为什么一个样本会得到满分。"]
        advice = next((todo[j] for j,a in enumerate(answers) if a!=QUIZ[j][2]),"试着向同学解释，为什么高点赞率和高多样性未必同时出现。")
        story+=f'<div class="hint next">{icon("spark")}<div><b>建议练习</b>　{advice}</div></div>'
    return page(f'''<div class="intro"><div><div class="eyebrow">学习报告</div><h1>从一次点赞，到主动选择</h1>
    <p>回顾自己的操作与模拟实验，看看你能否区分“我看到了什么”和“我会看到什么”。</p></div>
    <a class="button download" href="/learning.html">{icon("save")}保存当前报告</a></div>
    <section class="panel control"><h2>本次学习记录</h2>{story}</section>{test}
    <section class="panel control"><h2>下次刷信息流时，可以试试</h2>
    <p><b>主动寻找其他来源。</b> 如果连续看到相似内容，可以主动搜索另一个主题，比较不同来源的说法。</p>
    <p><b>先观察，再下结论。</b> 回看最近十条内容，数一数类别和来源。即使题材不同，观点也可能相近。</p>
    <p class="fine">本实验使用虚构标题和固定模拟偏好。它解释一种可能的机制，不能判断真实平台的算法或个人认知状态。答题只反映本次作答。</p></section>''','/report',offline)
