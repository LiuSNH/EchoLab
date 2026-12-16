const el = id => document.getElementById(id);
document.querySelectorAll('[data-dialog]').forEach(b => {
  b.onclick = () => el(b.dataset.dialog).showModal();
});
if (el('mix')) {
  const mix = el('mix'), initial = Number(mix.value);
  const bars = [...document.querySelectorAll('.bar')];
  const total = bars.reduce((a,b) => a + Number(b.dataset.weight), 0);
  let seen = false;
  function refresh() {
    const e = mix.value/100, preview = Number(mix.value) !== initial;
    el('percent').textContent = mix.value + '%';
    el('mixHint').textContent = preview ? '预览中。点击“应用到信息流”后才会改变抽样规则。' : '拖动滑块预览概率，点击应用后改变抽样规则。100% 表示各类别机会均等。';
    el('chartHint').textContent = seen ? '最近至多 50 条已反馈内容的实际占比。' : preview ? '预览中的抽中概率，尚未应用到信息流。' : '每一行表示下一条抽中该类别的机会。';
    for (const row of bars) {
      const p = seen ? Number(row.dataset.observed) : (1-e)*Number(row.dataset.weight)/total+e/bars.length;
      row.querySelector('i').style.width = (100*p)+'%';
      row.querySelector('b').textContent = (p*100).toFixed(1)+'%';
      if(row.querySelector('em'))row.querySelector('em').hidden = seen || preview;
    }
    document.querySelectorAll('[data-mode]').forEach(b => {
      const selected = (b.dataset.mode==='seen')===seen;
      b.classList.toggle('on',selected);b.setAttribute('aria-pressed',selected);
    });
  }
  mix.oninput = () => { seen = false;refresh() };
  document.querySelectorAll('[data-mode]').forEach(b => {
    b.onclick = () => { seen = b.dataset.mode==='seen';refresh() };
  });
  refresh();
}
if(el('run')) {
  const changed = () => {
    el('rateVal').textContent = el('rate').value+'%';
    el('pending').textContent='参数已改动，点击运行刷新结果。';
  };
  el('run').oninput=changed;
  document.querySelectorAll('.preset').forEach(b => b.onclick = () => { el('rate').value=b.dataset.rate; changed() });
  el('run').onsubmit=()=>{el('simulate').textContent='计算中…'};
}
if(el('round')) {
  const cursor = el('round');
  function seek() {
    const pos = Number(cursor.value) - 1;
    el('cursor').textContent = cursor.value;
    const topics = [];
    document.querySelectorAll('.lane').forEach(lane=>{
      const cells = lane.querySelectorAll('.tile');
      cells.forEach((cell,i)=>cell.classList.toggle('chosen',i===pos));
      const topic = cells[pos].dataset.name;
      lane.querySelector('b').textContent=topic;
      topics.push(topic);
    });
    el('clue').textContent = '第 '+cursor.value+' 轮，随机推荐选了'+topics[0]+'，兴趣推荐选了'+topics[1]+'，混合探索选了'+topics[2]+'。'+
      (new Set(topics).size===1 ? '这一轮结果相同，不能推断三种规则相同。' : '同一个随机数落到不同的概率区间，就可能抽中不同类别。');
  }
  cursor.oninput=seek;
  el('first').onclick=()=>{cursor.value=el('first').dataset.jump;seek()};
  seek();
}

if (el('startSource')) {
  const source = el('startSource'), favorite = el('run').elements.favorite;
  const ten = () => ['rednote','equal10'].includes(source.value);
  let previous = ten();
  const saved = [0, Number(source.dataset.top)];
  source.onchange = () => {
    const next = ten();
    if (previous !== next) {
      saved[+previous] = favorite.selectedIndex;
      const names = (next ? source.dataset.ten : source.dataset.six).split(',');
      favorite.replaceChildren(...names.map((n,i) => new Option(n, String(i))));
      favorite.selectedIndex = saved[+next];
      previous = next;
    }
    el('pending').textContent = '起点已改动，点击运行刷新结果。';
  };
}
