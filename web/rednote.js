// The Python process owns the notebook. The browser only reads a user-selected CSV.
(() => {
  let busy = false;
  const report = message => { el('rn-status').textContent = message; };
  const hasData = () => Number(el('rn-app').dataset.count) > 0;
  async function apply(action, extras = {}) {
    if (busy) return;
    const container = el('rn-app');
    busy = true;
    container.setAttribute('aria-busy', 'true');
    report('');
    try {
      const body = new URLSearchParams({v:container.dataset.version, action, ...extras});
      const res = await fetch('/rednote', {method:'POST', body});
      const html = await res.text();
      if (!res.ok) {
        report(res.status === 400 ? html : '读取失败，请检查 Python 终端。');
        return;
      }
      const doc = new DOMParser().parseFromString(html, 'text/html');
      const next = doc.getElementById('rn-app');
      if (!next) throw new Error('Missing response');
      const prev = document.activeElement;
      const key = ['source', 'topic', 'act'].find(k => prev.dataset[k]);
      const expanded = el('rn-format').open;
      container.replaceWith(next);
      el('rn-format').open = expanded;
      if (key) {
        const again = [...next.querySelectorAll('button')].find(b => b.dataset[key] === prev.dataset[key]);
        if (again) again.focus({preventScroll:true});
      }
      if (action === 'import') report('已导入 ' + next.dataset.count + ' 条记录。');
      if (action === 'clear') report('已清空小红书观察记录。');
    } catch (e) {
      report('无法确认结果。请检查 Python 是否仍在运行，刷新后先核对条数。');
    } finally {
      busy = false;
      container.removeAttribute('aria-busy');
    }
  }
  document.addEventListener('click', event => {
    const b = event.target.closest('#rn-app button');
    if (!b || busy) return;
    const {source, topic, act} = b.dataset;
    if (source) return apply('source', {source});
    if (topic) return apply('add', {topic});
    if (act === 'undo') return apply('undo');
    if (act === 'import') el('rn-file').click();
    if (act === 'print') window.print();
    if (act === 'clear' && confirm('清空本次小红书观察的所有来源？请先保存需要的 CSV。')) {
      apply('clear', {confirm:'yes'});
    }
  });
  document.addEventListener('change', async event => {
    if (event.target.id !== 'rn-file' || busy) return;
    const file = event.target.files[0];
    event.target.value = '';
    if (!file) return;
    if (file.size > 131072) return report('请选择 128 KB 以内的 UTF-8 CSV 文件。');
    if (hasData() && !confirm('验证成功后将替换全部小红书记录，是否继续？')) return;
    try {
      const csv = new TextDecoder('utf-8', {fatal:true}).decode(await file.arrayBuffer());
      if (!csv.trim()) return report('文件为空，请选择带有记录的 CSV。');
      await apply('import', {csv, replace:'yes'});
    } catch (e) { report('读取失败。请另存为 CSV UTF-8（逗号分隔）后再导入。'); }
  });
})();
