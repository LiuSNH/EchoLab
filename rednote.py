"""Independent, in-memory observations. No network client or account identifiers."""
import csv
import io
from collections import Counter
from dataclasses import dataclass, field

from model import concentration

TOPICS = ("学习", "科技", "美妆", "穿搭", "美食", "旅行", "运动", "娱乐", "生活", "其他")
SOURCES = ("发现页", "收藏", "点赞", "浏览记录")
HEADER = ("来源", "类别")
MAX_ROWS = 3000
MAX_BYTES = 128 * 1024


def encode_csv(rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(HEADER)
    writer.writerows(rows)
    return "\ufeff" + out.getvalue()


def parse_csv(text):
    """Only accept a fixed vocabulary. Validate the entire replacement first."""
    if len(text.encode('utf8')) > MAX_BYTES:
        raise ValueError("CSV 太大，请使用 128 KB 以内的文件。")
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""), strict=True)
    records = []
    try:
        if tuple(x.strip() for x in next(reader, [])) != HEADER:
            raise ValueError("首行应为「来源,类别」。请用英文逗号分隔，移除多余列。")
        for raw in reader:
            if not raw or (len(raw) == 1 and not raw[0].strip()):
                continue
            if len(raw) != 2:
                raise ValueError(f"第 {reader.line_num} 行应有两列。")
            source, topic = (cell.strip() for cell in raw)
            if source not in SOURCES:
                raise ValueError(f"第 {reader.line_num} 行的来源须为发现页、收藏、点赞或浏览记录。")
            if topic not in TOPICS:
                raise ValueError(f"第 {reader.line_num} 行的类别须与页面按钮一致。")
            records.append((source, topic))
            if len(records) > MAX_ROWS:
                raise ValueError(f"一次最多导入 {MAX_ROWS} 条记录。")
    except csv.Error as exc:
        raise ValueError(f"请检查第 {reader.line_num} 行的引号和逗号。") from exc
    if not records:
        raise ValueError("文件中没有记录。请在表头下添加数据。")
    return records


def describe(items):
    """Shares use this source's own denominator. Absence has no score."""
    counts = Counter(items)
    n = len(items)
    return dict(n=n, covered=len(counts), counts=counts,
                shares=[100 * counts[t] / n if n else None for t in TOPICS],
                score=concentration(items, len(TOPICS)))


def compare(a, b, other):
    if not a["n"] or not b["n"]:
        return None
    # Use integer cross-products to resolve ties without rounding error.
    delta = [b["counts"][t] * a["n"] - a["counts"][t] * b["n"] for t in TOPICS]
    biggest = max(map(abs, delta))
    if not biggest:
        return "两组的各类别占比相同。不同样本也可能有相同的分布。"
    i = next(i for i, d in enumerate(delta) if abs(d) == biggest)
    direction = "高" if delta[i] > 0 else "低"
    gap = 100 * biggest / (a["n"] * b["n"])
    amount = "不到 0.1" if gap < .05 else f"{gap:.1f}"
    return (f"「{TOPICS[i]}」在{other}中占 {b['shares'][i]:.1f}%，"
            f"在发现页中占 {a['shares'][i]:.1f}%，前者{direction} {amount} 个百分点。")


@dataclass
class Notebook:
    rows: list = field(default_factory=list)
    active: str = SOURCES[0]
    other: str = SOURCES[1]
    version: int = 0

    def items(self, source):
        return [t for s, t in self.rows if s == source]

    def apply(self, form):
        if form.get("v") != str(self.version):
            raise ValueError("页面已更新。请刷新后查看最新记录。")
        action = form.get("action")
        if action == "source":
            source = form.get("source")
            if source not in SOURCES:
                raise ValueError("请选择有效的笔记来源。")
            self.active = source
            if source != SOURCES[0]:
                self.other = source
        elif action == "add":
            topic = form.get("topic")
            if topic not in TOPICS:
                raise ValueError("请选择页面上的类别。")
            if len(self.rows) >= MAX_ROWS:
                raise ValueError("已记录 3000 条。请先保存，再清空开始下一批。")
            self.rows.append((self.active, topic))
        elif action == "undo":
            last = next((i for i in reversed(range(len(self.rows)))
                         if self.rows[i][0] == self.active), None)
            if last is None:
                raise ValueError("当前来源还没有记录。")
            self.rows.pop(last)
        elif action == "import":
            validated = parse_csv(form.get("csv", ""))
            if self.rows and form.get("replace") != "yes":
                raise ValueError("请确认替换现有记录。")
            self.rows = validated
            self.active = validated[0][0]
            self.other = next((s for s, _ in validated if s != SOURCES[0]), SOURCES[1])
        elif action == "clear" and form.get("confirm") == "yes":
            self.rows.clear()
            self.active, self.other = SOURCES[:2]
        else:
            raise ValueError("操作无效。")
        self.version += 1


def interest_profile(book):
    """Equal source shares plus one prior vote per category, independent of sample size."""
    groups = [(s, describe(book.items(s))) for s in SOURCES[1:]]
    groups = [(s, g) for s, g in groups if g['n']]
    if not groups:
        return None
    k = len(TOPICS)
    shares = [sum(g['counts'][t] / g['n'] for _, g in groups) / len(groups)
              for t in TOPICS]
    weights = [round(1 + k * p, 6) for p in shares]
    return dict(weights=weights, shares=shares, top=shares.index(max(shares)),
                total=sum(g['n'] for _, g in groups), groups=groups)
