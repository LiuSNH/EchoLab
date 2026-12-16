import bridge
"""Presentation for the optional field observation exercise."""
import views
from rednote import Notebook, SOURCES, TOPICS, compare, describe
from views import icon

TIPS = (
    "按从左到右、从上到下的顺序，连续记录发现页的普通笔记。没点开也算，广告和直播跳过。",
    "打开小红书「我 → 收藏」，从最近一条开始依次记录。不要只挑一个收藏专辑。",
    "从自己最近赞过的笔记开始，按列表顺序记录。这里看到的全是你已经点赞的内容。",
    "从浏览记录里最近打开的笔记开始。只记打开过的内容，没点开的卡片不算在这里。",
)
SYMBOLS = (
    'M12 5Q6 2 2 5V19Q6 16 12 19Q18 16 22 19V5Q18 2 12 5V19',
    'M6 6H18V18H6ZM10 10H14V14H10ZM9 3V6M15 3V6M3 9H6M3 15H6M9 18V21M15 18V21M18 9H21M18 15H21',
    'M6 3V11M2 7H10M16 5Q16 13 9 14Q16 15 16 22Q16 15 23 14Q16 13 16 5Z',
    'M8 3Q12 9 16 3L22 7L19 12L17 11V21H7V11L5 12L2 7Z',
    views.ICONS['Food'], views.ICONS['Travel'], views.ICONS['Sport'],
    'M5 5H19Q22 5 22 8V16Q22 19 19 19H5Q2 19 2 16V8Q2 5 5 5ZM10 9L15 12L10 15Z',
    'M3 11L12 3L21 11M5 10V21H19V10M10 21V15H14V21',
    'M4 5H10V11H4ZM14 5H20V11H14ZM4 15H10V21H4ZM14 18H20M17 15V21',
)


def counter_panel(book):
    items = book.items(book.active)
    total = len(book.rows)
    sources = ''.join(
        f'<button data-source="{s}" aria-pressed="{str(book.active == s).lower()}">{s} <b>{len(book.items(s))}</b></button>'
        for s in SOURCES)
    buttons = ''.join(
        f'<button data-topic="{t}"><svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>{t}</button>'
        for t, path in zip(TOPICS, SYMBOLS))
    recent = ''.join(f'<span>{t}</span>' for t in items[-5:])
    last = recent or '这组还没有记录'
    return f'''<section class="panel rn-card rn-edit">
      <div class="spread"><h2>记录笔记</h2><span class="fine">共 {total} 条</span></div>
      <div class="rn-sources" aria-label="选择记录来源">{sources}</div>
      <p class="rn-tip">{TIPS[SOURCES.index(book.active)]}</p>
      <div class="spread rn-question"><b>{book.active} · 第 {len(items)+1} 条</b><span class="fine">点一个主类别即可记录</span></div>
      <div class="rn-grid">{buttons}</div>
      <div class="spread rn-last"><span>最近</span><div>{last}</div>
        <button data-act="undo" class="plain" {"" if items else "disabled"}>{icon("undo")}撤销</button></div>
      <div class="rn-files">
        <button class="light" data-act="import">导入 CSV</button>
        <input id="rn-file" hidden type="file" accept=".csv,text/csv" aria-label="选择两列 CSV 文件">
        {('<a class="primary button" href="/rednote.csv" download>保存 CSV</a>' if total else '<button disabled class="primary">保存 CSV</button>')}
        <button class="plain" data-act="clear" {"" if total else "disabled"}>清空全部</button>
      </div>
      <p class="rn-note">仅在本机暂存。停止 Python 前请保存 CSV，下次导入可继续记录。</p>
      <details id="rn-format"><summary>查看导入格式和分类规则</summary>
        <p>用 UTF-8 CSV，首行写「来源,类别」，用英文逗号。来源与页面上方四个按钮一致，类别取上面十个选项。只导入这两列，不要提交账号、正文、链接或原始个人信息文件。</p>
        <pre>来源,类别
发现页,美食
发现页,穿搭
收藏,学习</pre>
        <p>每行一条。跨类别时选主要内容，拿不准就选「其他」。生活可包含家居、宠物与日常。各组请用同一套规则。一次最多 3000 条，成功导入将替换全部记录。</p>
        <a href="/rednote-template.csv" download>下载空白模板</a>
      </details>
    </section>'''


def mini(label, info, cls):
    n = info['n']
    measure = (f"覆盖 {info['covered']}/10 类　集中度 {info['score']:.1f}"
               if n else '暂未采样')
    return f'<div class="rn-kpi {cls}"><b>{label} · {n} 条</b><span>{measure}</span></div>'


def chart(book):
    other = book.other
    a, b = [describe(book.items(s)) for s in (SOURCES[0], other)]
    head = f'''<div class="rn-metrics">{mini("发现页", a, "rn-a")}{mini(other, b, "rn-b")}</div>'''
    if not a['n'] and not b['n']:
        return head + f'''<div class="rn-empty">
          <h3>先从发现页的第一条开始</h3>
          <p>每记一条，图表就会更新。建议先各记 30 条，练习比较两组的主题分布。</p>
          <div><b>01</b><span><strong>发现页</strong>　我看到了什么？</span></div>
          <div><b>02</b><span><strong>{other}</strong>　我主动选了什么？</span></div>
          <div><b>03</b><span><strong>比较</strong>　哪类内容的占比差得最多？</span></div></div>'''
    def bar(group, label, index, cls):
        share = group['shares'][index]
        display = '—' if share is None else f'{share:.1f}%'
        count = group['counts'][TOPICS[index]]
        return (f'<div class="rn-row {cls}" title="{label} · {count}/{group["n"]} 条">'
                f'<div><i style="width:{share or 0:.6f}%"></i></div>'
                f'<span aria-label="{label} {count} 条 {display}">{display}</span></div>')
    both = a['n'] and b['n']
    indices = sorted(range(len(TOPICS)), key=lambda j: -max(a['shares'][j] or 0, b['shares'][j] or 0))
    rows = ''.join(
        f'<div class="rn-pair"><strong>{TOPICS[i]}</strong><div>'
        + (bar(a, '发现页', i, 'rn-a') if a['n'] else '')
        + (bar(b, other, i, 'rn-b') if b['n'] else '') + '</div></div>'
        for i in indices if a['counts'][TOPICS[i]] or b['counts'][TOPICS[i]])
    text = compare(a, b, other)
    if not both:
        info, label, missing = (a, "发现页", other) if a["n"] else (b, other, "发现页")
        ix = indices[0]
        text = (f"{label}的 {info['n']} 条里有 {info['counts'][TOPICS[ix]]} 条「{TOPICS[ix]}」，"
                f"占 {info['shares'][ix]:.1f}%。再记录「{missing}」就能比较。")
    title = '占比差异' if both else '当前样本'
    return head + f'''<div class="rn-chart">{rows}</div>
        <div class="hint"><span><b>{title}　</b>{text}</span></div>
        <p class="rn-note">各组按自己的总条数计算占比。只显示出现过的类别。两组可能来自不同时段，占比之差无法说明一条推荐被点击、点赞或收藏的概率。</p>'''


def extra(book):
    """A one-step teaching example, never written into the observed counts."""
    feed = describe(book.items(SOURCES[0]))
    if not feed['n']:
        return ''
    i = feed['shares'].index(max(feed['shares']))
    share = feed['shares'][i]
    mixed = 0.7 * share + 0.3 * 100 / len(TOPICS)
    return f'''<section class="panel rn-card rn-explore">
      <div class="eyebrow">假设推演 · 和上方实测分开</div>
      <h2>如果把 30% 的位置留给随机探索</h2>
      <p>以发现页样本占比作为起点，保留 70% 的原分布，另外 30% 在十个类别之间均分。
      「{TOPICS[i]}」的占比将从 <b>{share:.1f}%</b> 变成 <b>{mixed:.1f}%</b>。
      这只是一次数学推演，不能预测小红书下一条会推荐什么。</p></section>'''


def body(book):
    return f'''<div id="rn-app" data-version="{book.version}" data-count="{len(book.rows)}">
        <div class="split">{counter_panel(book)}
        <section class="panel rn-card rn-results"><div class="spread"><h2>类别占比</h2>
        <button class="plain" data-act="print" {"" if book.rows else "disabled"}>打印对比图</button></div>
        {chart(book)}</section></div>
        {bridge.preview(book)}{extra(book)}
        </div>'''


def page(book):
    sample = Notebook(rows=[("发现页", x) for x in ["美食"]*5 + ["学习"]*3 + ["穿搭"]*2]
                      + [("收藏", x) for x in ["美食"]*2 + ["学习"]*7 + ["旅行"]])
    return views.page(f'''<div class="rn">
       <div class="intro"><div><div class="eyebrow">小红书观察 · 个人样本</div>
       <h1>我刷到的和我收藏的一样吗？</h1>
       <p>导入记录后，<a href="#personal">查看兴趣画像并运行实验 ↓</a>。</p></div>
       <button class="light" data-dialog="rn-demo">看虚构示例</button></div>
       <noscript>请打开浏览器的 JavaScript 后再记录。</noscript>
       <p id="rn-status" role="status"></p>
       {body(book)}
       <section class="rn-method"><b>怎么解读这张图？</b>
       <p>集中度从 0 到 100。十类均分时为 0，全部属于一类时为 100。少量笔记也可能得到高分。
       同一条笔记可以分别出现在两组里。只记录个人样本，无法得出平台整体结论，也不能据此判定自己陷入信息茧房。</p>
       <details><summary>计算方式与课堂实验的关系</summary>
       <p>集中度 = 100 × (1 − H / log₂10)，H = −Σ pᵢ log₂ pᵢ，只对有记录的类别求和。
       记录来源切换到收藏、点赞或浏览记录时，右侧会切换比较对象。分组始终独立。选择小红书画像后，十类汇总权重用于对照实验并进入学习报告。原始明细仅保留在观察页。</p>
       </details></section>
       <dialog id="rn-demo"><form method="dialog"><button class="close" aria-label="关闭示例">×</button></form>
       <div class="eyebrow">虚构示例 · 不计入你的记录</div><h2>如何读出两个列表的不同？</h2>
       {chart(sample)}<p>这里的 70% 表示 10 条收藏里有 7 条是学习类。要计算学习笔记的收藏率，还需要逐条追踪哪些推荐被收藏。</p></dialog>
       </div>''', '/rednote')
