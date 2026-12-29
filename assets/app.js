(() => {
'use strict';
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)];
const toast=$('#toast');let messageTimer=null;
function tell(s){if(!toast)return;toast.textContent=s;toast.classList.add('show');clearTimeout(messageTimer);messageTimer=setTimeout(()=>toast.classList.remove('show'),2200)}
async function copyText(s){try{if(navigator.clipboard&&window.isSecureContext)await navigator.clipboard.writeText(s);else {const t=document.createElement('textarea');t.value=s;document.body.append(t);t.select();if(!document.execCommand('copy'))throw Error('copy failed');t.remove()}tell('复制成功，可以直接粘贴使用');}catch(e){tell('复制失败，请手动选中文本');}}
$$('[data-copy]').forEach(b=>b.addEventListener('click',()=>copyText(b.dataset.copy)));
let selected='全部';const query=$('#prompt-search');const cards=$$('.prompt-card');const tabs=$$('.tab');
function filter(){const q=(query?.value||'').trim().toLowerCase();let shown=0;cards.forEach(c=>{const yes=(selected==='全部'||c.dataset.category===selected)&&(!q||(c.textContent+' '+c.dataset.prompt).toLowerCase().includes(q));c.classList.toggle('hide',!yes);shown+=Number(yes)});const n=$('#prompt-count');if(n)n.textContent=`当前显示 ${shown} / ${cards.length} 个模板`;const empty=$('#no-results');if(empty)empty.hidden=shown>0;}

$('#prompt-count').setAttribute('role','status');
const clearTasks = document.createElement('button');
clearTasks.type='button';
clearTasks.id='reset-tasks';
clearTasks.className='search-again';
clearTasks.textContent='清空筛选，查看全部模板';
clearTasks.addEventListener('click', () => {
  query.value='';
  tabs.find(t=>t.dataset.cat==='全部').click();
  query.focus();
});
$('#no-results').append(clearTasks);
query?.addEventListener('input',filter);tabs.forEach(t=>t.addEventListener('click',()=>{selected=t.dataset.cat;tabs.forEach(x=>x.setAttribute('aria-pressed',String(x===t)));filter()}));filter();
$$('.copy-prompt').forEach(b=>b.addEventListener('click',()=>{const p=b.closest('.prompt-card');copyText(p?.dataset.prompt||'')}));
const fields=['#goal','#audience','#materials','#deliverable','#limitations'];
function taskText(){const v=fields.map(x=>$(x)?.value.trim()||'');return `【目标】${v[0]||'请明确你真正要完成的工作'}\n【交付对象】${v[1]||'请描述由谁验收'}\n【输入材料】${v[2]||'请列出可用材料和来源'}\n【范围与约束】${v[4]||'没有授权的文件和系统不可使用'}\n【执行要求】先给三步计划；关键动作先确认；发现未知不猜测。\n【输出格式】${v[3]||'可编辑 Markdown / CSV + 文件清单'}\n【验收标准】事实可溯源、数据能复算、文件可打开、可回滚、敏感信息不外泄。\n【人工确认】外发、发布、付款、删除、覆盖和权限更改前必须暂停。\n【收尾报告】请列出完成/未完成/待核验事项，以及输出路径。`}
function renderTask(){const box=$('#task-preview');if(box)box.textContent=taskText()}
fields.forEach(f=>$(f)?.addEventListener('input',renderTask));renderTask();$('#copy-task')?.addEventListener('click',()=>copyText(taskText()));$('#download-task')?.addEventListener('click',()=>{const blob=new Blob([taskText()],{type:'text/markdown;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='my-doubao-task-protocol.md';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);tell('任务协议已导出')});
const calcFields=['#manual','#setup','#wait','#review','#rework','#repeat'];
$('#calculator .calcform').hidden=false;
$('#calc-static').hidden=true;
function calc(){
  const inputs=calcFields.map(k=>$(k));
  const invalid=inputs.filter(el=>!el.validity.valid||!Number.isSafeInteger(el.valueAsNumber));
  inputs.forEach(el=>el.setAttribute('aria-invalid',String(invalid.includes(el))));
  const result=$('#calc-result'),month=$('#calc-month'),warning=$('#calc-message');
  function pause(reason){
    warning.textContent=reason;
    result.classList.remove('negative');
    result.textContent='—';
    month.textContent='';
  }
  if(invalid.length){
    pause('请检查“'+invalid[0].labels[0].textContent.trim()+'”，填写非负整数，不能留空。');
    return;
  }
  const [manual,setup,wait,review,rework,repeat]=inputs.map(el=>el.valueAsNumber);
  const net=manual-setup-wait-review-rework;
  if(!Number.isSafeInteger(net)||!Number.isSafeInteger(net*repeat)){
    pause('数值过大，无法可靠估算。请核对耗时和次数。');
    return;
  }
  warning.textContent='';
  if(result){result.textContent=(net>=0?'+':'')+net.toFixed(0)+' 分钟';result.classList.toggle('negative',net<0)}if(month)month.textContent=`每月 ${repeat} 次：${(net*repeat/60).toFixed(1)} 小时（假设条件下的估算，非真实收益）`;}
calcFields.forEach(s=>$(s)?.addEventListener('input',calc));calc();
})();


/* Bilingual task reader. The share link only carries the selected public example. */
;(() => {
  'use strict';
  const one = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const root = document.documentElement;
  const langKey = 'doubao-work-handbook.language';
  const params = new URLSearchParams(location.search);
  let saved = '';
  try { saved = localStorage.getItem(langKey) } catch {}
  const requested = params.get('lang');
  const valid = lang => ['zh', 'en'].includes(lang);
  let english = valid(requested) ? requested === 'en' : valid(saved) ? saved === 'en' :
      !/^zh(?:-|$)/i.test(navigator.language || 'zh');
  const t = (zh, en) => english ? en : zh;
  const current = new Map();
  const pick = (key, options) => {
    const index = options.indexOf(params.get(key));
    return index < 0 ? 0 : index;
  };
  const status = one('.book-pop');
  let delay;
  function say(message) {
    status.textContent = message;
    clearTimeout(delay);
    delay = setTimeout(() => { status.textContent = '' }, 3000);
  }
  const manual = one('.manual-copy');
  async function copy(value, result) {
    try {
      await navigator.clipboard.writeText(value);
      say(result || t('已复制，可直接粘贴','Copied to clipboard'));
    } catch {
      const field = manual.querySelector('textarea');
      field.value = value;
      field.rows = value.length < 50 ? 1 : 5;
      if (!manual.open) manual.showModal();
      field.focus();
      field.select();
    }
  }
  function choose(selector,fn) {
    const items = all(selector);
    return items.map((item,i) => {
      item.addEventListener('click', () => {
        items.forEach((el,j) => el.setAttribute('aria-pressed', String(j===i)));
        fn(i);
      });
      return item;
    });
  }
  const lang = one('.book-lang');
  const menu = one('.book-more');
  const toggle = one('.book-menu');
  function openMenu(show) {
    menu.hidden = !show;
    menu.classList.toggle('open', show);
    toggle.setAttribute('aria-expanded', String(show));
    toggle.querySelector('path').setAttribute('d', show ? 'M5 5l14 14M5 19L19 5' : 'M3 7h18M3 12h18M3 17h18');
    toggle.setAttribute('aria-label',show ? t('关闭菜单','Close menu') : t('打开菜单','Open menu'));
  }
  toggle.addEventListener('click', () => openMenu(menu.hidden));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !menu.hidden) {
      openMenu(false);
      toggle.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!toggle.contains(event.target) && !menu.hidden) openMenu(false);
    const wx = event.target.closest('.book-wechat, [data-copy-wechat], [data-wechat], [data-copy="wechat"], [data-copy="AIPMAndy"], #wechatCopy');
    if (wx) {
      event.preventDefault();
      event.stopImmediatePropagation();
      copy('AIPMAndy', t('已复制微信号 AIPMAndy','WeChat ID copied · AIPMAndy'));
    }
  },true);
  document.addEventListener('focusin', e => {
    if (!menu.hidden && !one('.book-bar').contains(e.target)) openMenu(false);
  });
  matchMedia('(min-width:1024px)').addEventListener('change', () => openMenu(false));
  one('.book-share').addEventListener('click', () => takeaway.share());
  all('[data-lesson-copy]').forEach(button => button.addEventListener('click', () => {
    copy(button.closest('.practice').querySelector('p').innerText);
  }));
  function showTarget(id) {
    const el = document.getElementById(id);
    if (!el) return;
    if (id==='edition' || el.closest('.original-source,.book-end')) root.classList.add('show-source');
    if (el.matches('details')) el.open = true;
    const detail = el.querySelector('details.lesson-detail');
    if (detail) detail.open = true;
    const trigger = el.querySelector('.team-trigger');
    if (trigger?.getAttribute('aria-expanded') === 'false') trigger.click();
  }
  document.addEventListener('click',event => {
    const anchor = event.target.closest('a[href^="#"]');
    if (anchor) showTarget(anchor.hash.slice(1));
  });
  window.addEventListener('hashchange',() => showTarget(location.hash.slice(1)));
  function jumpTo(id) {
    showTarget(id);
    const node = document.getElementById(id);
    if (!node) return;
    if (location.hash !== '#'+id) location.hash = id;
    node.tabIndex = -1;
    node.focus({preventScroll:true});
    node.scrollIntoView({block:'start'});
  }
  const examples = [
  [
    "meeting",
    "整理例会待办",
    "Meeting actions",
    "从纪要提取负责人、动作和期限，没说的写待确认。",
    "Extract owners, actions and deadlines. Mark any missing detail as unconfirmed.",
    "模拟会议记录",
    "Fictional meeting notes",
    "项目负责人",
    "Project lead",
    "行动表",
    "Action list",
    "小林 · 竞品功能对照",
    "Lin · Compare features",
    "周五 18:00",
    "Fri 18:00",
    "小周 · 演示初稿",
    "Zhou · Demo draft",
    "周四",
    "Thu",
    "小吴 · 权限清单",
    "Wu · Check access",
    "待确认",
    "Unconfirmed"
  ],
  [
    "weekly",
    "写项目周报",
    "Weekly update",
    "根据本周记录列出进展、证据与阻塞，区分计划和已完成的工作。",
    "Use the weekly notes to separate completed work, evidence, blockers and upcoming plans.",
    "模拟工作日志",
    "Sample work log",
    "部门经理",
    "Team lead",
    "周报摘要",
    "Weekly summary",
    "整理 12 条访谈摘录",
    "12 interview notes",
    "已完成",
    "Done",
    "首页文案评审",
    "Review copy",
    "待反馈",
    "In review",
    "下周上线排期",
    "Plan release",
    "待确认",
    "Unconfirmed"
  ],
  [
    "research",
    "对照竞品",
    "Product comparison",
    "按同一标准比较两份公开资料，逐行注明出处，信息缺失时保留空白并列为待确认。",
    "Compare two public documents using the same criteria. Cite the source for each row and list any missing information.",
    "两份虚构产品说明",
    "Two mock product sheets",
    "产品经理",
    "Product manager",
    "功能对照表",
    "Feature matrix",
    "产品 A · 离线阅读",
    "A · Offline reading",
    "文档第 2 页",
    "Sheet p. 2",
    "产品 B · 导出 CSV",
    "B · CSV export",
    "文档第 4 页",
    "Sheet p. 4",
    "跨端同步",
    "Device sync",
    "待确认",
    "Unconfirmed"
  ]
];

  const columns = ['goal','audience','materials','deliverable','limitations'];
  let active = pick('sample',examples.map(row => row[0]));
  const tabs = choose('.docs-switch button',i => {active = i;renderTask()});
  function entry(n) { return examples[active][english ? n+1 : n] }
  function values() {
    return [entry(3),entry(7),entry(5),entry(9)+' · Markdown',
      t('保留原文件。列出缺失信息，不猜测，也不发送。','Keep the originals intact. List missing details, never invent them, and do not send anything.')];
  }
  function renderTask() {
    current.set('sample',examples[active][0]);
    tabs.forEach((tab,j) => tab.setAttribute('aria-pressed',String(j===active)));
    one('#sheet-no').textContent = '0' + (active+1);
    one('#sheet-kind').textContent = entry(9);
    one('#sheet-brief').textContent = entry(3);
    all('.paper-content li').forEach((el,j) => {
      el.firstElementChild.textContent = entry(11+j*4);
      el.lastElementChild.textContent = entry(13+j*4);
    });
    takeaway.update();
  }
  let touched = false;
  columns.forEach(id => one('#'+id).addEventListener('input',e=>{if(e.isTrusted)touched=true}));
  one('#use-sheet').addEventListener('click',() => {
    if(touched && !confirm(t('用这份示例替换当前委托书里的编辑内容？','Replace your current edits with this example?')))return;
    const parts=values();
    columns.forEach((id,j) => {one('#'+id).value = parts[j]});
    one('#goal').dispatchEvent(new Event('input',{bubbles:true}));
    touched = false;
    jumpTo('builder');
    one('#goal').focus({preventScroll:true});
  });
  one('#copy-sheet').addEventListener('click', () => {
    const keys = t(['目标','验收人','输入','输出','限制'],['Task','Reviewer','Input','Output','Limits']);
    const text = values().map((value,j) => keys[j] + ' — ' + value).join('\n');
    copy(text + '\n' + t('先给计划，再逐行附上证据。把所有需要人确认的决定留在草稿里。','Start with a plan. Cite the evidence for each row. Leave all decisions pending human review.'));
  });

  // The companion index points to the same roles, chapter IDs and templates as the full edition.
  const entries = [
  [
    "Meeting notes to actions",
    "Turn the notes into a table of owners, actions, deadlines and evidence. Flag missing details for the host. Do not send any reminders."
  ],
  [
    "File naming plan",
    "Sort 15 sample names by project and date. Propose consistent names, flag collisions and show an old-to-new mapping without renaming files."
  ],
  [
    "Request to plan",
    "Break the request into an outcome, inputs, dependencies and a two-week plan. Flag assumptions and questions for the owner."
  ],
  [
    "Executive summary",
    "Draft one page explaining the decision needed, evidence, risks and open questions. Cite the page behind each number."
  ],
  [
    "Weekly report",
    "Organize the work log into completed work, evidence, blockers and next steps. Separate plans from results and leave unknown dates blank."
  ],
  [
    "Presentation outline",
    "Use the approved research to outline slides. Give each slide one claim, source, visual idea and speaker note. List any unsupported claims."
  ],
  [
    "Contract details",
    "Extract parties, dates and obligations from a fictional contract. Cite the original pages and flag ambiguous terms for qualified review."
  ],
  [
    "Document consistency",
    "Compare headings, dates and terms in three samples. Draft a style sheet, flag conflicts and suggest edits without changing the originals."
  ],
  [
    "Sales data",
    "Check a synthetic order sheet for duplicate IDs and missing values. Show totals per product and a second calculation of the grand total."
  ],
  [
    "Conversion funnel",
    "Define each stage using the supplied events. Count unique visitors, state each denominator and locate the largest drop."
  ],
  [
    "Budget variance",
    "Align planned and actual costs by date, currency and category. Compute differences and cite each source row."
  ],
  [
    "Daily metrics",
    "Extract the agreed indicators with dates, formulas and source columns. Show an exception list for missing data."
  ],
  [
    "Competitor research",
    "Compare three features using public product pages. Include dates and source links. Leave unconfirmed capabilities open."
  ],
  [
    "Industry brief",
    "Summarize three developments, their dates, evidence and impact. Label opinions and consider evidence against each interpretation."
  ],
  [
    "Tender requirements",
    "Compare the public notices. Extract requirements, deadlines and exceptions with source links. Flag differences for human review."
  ],
  [
    "Feishu meeting follow-up",
    "Draft assignments from anonymized notes. Cite the action, owner and date. Leave the messages unsent for the host."
  ],
  [
    "Feishu retrospective",
    "Group project notes into objectives, results, decisions and missed assumptions. Cite a dated record and propose one change."
  ],
  [
    "Knowledge search",
    "Answer from the approved documents only. Cite each title and section and report gaps or conflicting claims separately."
  ],
  [
    "Open source post ideas",
    "Find three useful details in the project README. Draft one short post per finding with a link to the original evidence."
  ],
  [
    "Long-form writing",
    "Draft a claim-by-claim outline. Separate verified facts from commentary and list missing interviews before drafting."
  ],
  [
    "Short video script",
    "Outline a 15-second storyboard with duration, narration, scene and asset requirements. Check the total time and flag rights to confirm."
  ],
  [
    "Adapt a post",
    "Rewrite the approved draft for three audiences. Keep names and dates consistent, explain the changes and do not publish."
  ],
  [
    "AI job skills",
    "Group the sample job descriptions by recurring skill. Cite an example and suggest a portfolio sample for each group."
  ],
  [
    "Interview practice",
    "Ask one follow-up question at a time using a redacted résumé and job description. Flag any unsupported claims."
  ],
  [
    "Customer acquisition",
    "Map a fictional journey from first contact to repeat purchase. Identify gaps and propose one test with a measurable outcome."
  ],
  [
    "Decision memo",
    "Draft a one-page memo explaining the decision, two options and their risks. Include the strongest objection to the recommended option."
  ],
  [
    "Client proposal",
    "Prepare a scope, deliverables and review stages from the anonymized request. Flag missing inputs. Leave prices and dates for confirmation."
  ],
  [
    "Weekly briefing",
    "Define sources, time zone, output location and response to empty inputs. Preview a draft without enabling any schedule."
  ],
  [
    "Repository digest",
    "Read the supplied change log. Group entries by area and flag potential breaking changes with references. Do not edit files."
  ],
  [
    "Approval review",
    "List external messages, payments, deletions and permission changes. Record the required approval and pause before any action."
  ],
  [
    "Delivery checklist",
    "Match requested items to files, evidence and acceptance rules. Distinguish missing work from untested work."
  ],
  [
    "Migration inventory",
    "List reusable instructions, sample inputs and output formats. Flag tool-specific dependencies and sensitive details to exclude."
  ]
];
  const finder = one('#index-search');
  const list = one('#index-results');
  const more = one('#index-more');
  const tally = one('#index-tally');
  let limit = 5;
  function node(tag, text) {
    const element = document.createElement(tag);
    element.textContent = text;
    return element;
  }
  function renderIndex() {
    const query = finder.value.trim().toLowerCase();
    const hits = entries.map(([title,brief],index)=>({title,brief,index})).filter(row =>
      (row.title+' '+row.brief).toLowerCase().includes(query)
    );
    const fragment = document.createDocumentFragment();
    hits.slice(0,limit).forEach(({title,brief,index}) => {
      const detail = document.createElement('details');
      const n = String(index+1).padStart(2,'0');
      const heading = node('summary',title);
      heading.prepend(node('span',n));
      const intro = node('p',brief);
      const action = node('button','Copy exercise');
      action.type='button';
      action.addEventListener('click',() => copy(title+'\n\n'+brief));
      const original = node('a','Full version in Chinese ↗');
      const card=all('.prompt-card')[index];
      card.id='template-'+n;
      original.href='#'+card.id;
      original.addEventListener('click',()=>{
        one('#prompt-search').value='';
        one('[data-cat="全部"]').click();
      });
      detail.append(heading,intro,action,original);
      fragment.append(detail);
    });
    list.replaceChildren(fragment);
    tally.textContent = hits.length ? hits.length + ' of ' + entries.length : 'No matches. Try a shorter term.';
    more.hidden = hits.length <= limit;
    more.textContent = 'Show all '+hits.length;
  }
  finder.addEventListener('input',()=>{limit=5;renderIndex()});
  one('#index-clear').addEventListener('click',()=>{
    finder.value='';
    limit=5;
    renderIndex();
    finder.focus();
  });
  more.addEventListener('click',()=>{
    limit=entries.length;
    renderIndex();
    list.querySelectorAll('summary')[5]?.focus();
  });
  renderIndex();

  // This exercise runs entirely on this page, including feedback and reset.
  const checkForm = one('#practice-check form');
  const result = checkForm.querySelector('.feedback');
  checkForm.addEventListener('submit', event => {
    event.preventDefault();
    const v = Object.fromEntries(new FormData(checkForm));
    const matches = v.due==='1' && v.owner==='1' && v.figures==='1';
    result.textContent = matches ? "Correct. Maya owns the outline due Friday. The figures still need an owner and a date. Ask the meeting host about both." : "Try again. Only the first sentence names a person and a date. Do not carry them over to the second action.";
    if (result.getBoundingClientRect().bottom > innerHeight) result.scrollIntoView({block:'nearest'});
  });
  checkForm.addEventListener('input', () => { result.textContent = '' });
  checkForm.addEventListener('reset', () => {
    result.textContent = '';
    checkForm.querySelector('input,select').focus();
  });
  all('.to-index,.end-index,.read-return a').forEach(link => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      link.closest('dialog')?.close();
      jumpTo('field-index');
    });
  });

  // Only public, enumerated examples go into URLs. Notes and checkmarks stay in memory.
  const takeaway=(() => {
    const edition="doubao-work-handbook";
    const text=selector=>one(selector).textContent.trim();
    const shared=params.get('via')==='example';
    const origin=shared?'example':document.referrer.startsWith('https://aipmandy.github.io/FreeKit/')?'freekit':document.referrer?'referral':'direct';
    const recorded=new Set();
    function metric(name){
      if(recorded.has(name))return;
      recorded.add(name);
      const key='freekit.'+edition+'.'+origin+'.'+name;
      try{sessionStorage.setItem(key,String((Number(sessionStorage.getItem(key))||0)+1))}catch{}
      document.dispatchEvent(new CustomEvent('freekit:handbook',{detail:{edition,origin,name,language:t('zh','en')}}));
    }
    function sampleURL(){
      const address=new URL(one('link[rel="canonical"]').href);
      current.forEach((value,key)=>address.searchParams.set(key,value));
      address.searchParams.set('lang',t('zh','en'));
      address.searchParams.set('via','example');
      address.hash='take-home';
      return address.href;
    }
    function selection(){
      const rows=all('.paper-content li').map(el=>el.firstElementChild.textContent+' — '+el.lastElementChild.textContent);
      return [text('#sheet-kind'),text('#sheet-brief')+'\n'+rows.join('\n')];
    }
    function steps(){
      return [
        t("对照原始记录，把每条结论标成已确认、推测或待补充。", "Check the source notes. Mark each claim as confirmed, inferred or missing."),
        [
          t("逐项核对负责人、动作和期限。小吴的截止时间应列为待确认。", "Check owner, action and deadline. Keep Wu’s due date unconfirmed."),
          t("把已完成、待反馈和待确认分开。下周的排期不能计入本周成果。", "Separate completed work, pending feedback and open questions. Keep next week’s schedule out of this week’s results."),
          t("逐条回到原页核实。产品没有提到的功能标为待确认。", "Check each feature against its source page. Flag unmentioned features as unconfirmed.")
        ][active],
        t("请接收人核对最容易误解的一项，确认后再发正式版本。", "Ask the recipient to review the most ambiguous item before releasing the final version.")
      ];
    }
    const sheet=one('#take-home');
    // Keep classic handbook controls usable if the browser still has an earlier page.
    if(!sheet)return {begin(){},update(){},share:()=>copy(sampleURL())};
    const open=document.createElement('button');
    open.id='take-open';
    open.type='button';
    open.setAttribute('aria-expanded','false');
    open.setAttribute('aria-controls','take-home');
    one(".desk .paper-preview").append(open);
    const get=id=>sheet.querySelector('#take-'+id);
    const boxes=Array.from(sheet.querySelectorAll('input[type="checkbox"]'));
    const draftFields=[get('goal'),get('issue')];
    let previous,missing=false;
    const name=()=>t("交付核对表", "Delivery review");
    const topic=()=>t("把重复工作整理成可交付的服务", "Turning recurring work into a service");
    function sum(){
      const count=boxes.filter(b=>b.checked).length;
      get('progress').textContent=count===3?t('已核对 3 项','All 3 checked'):t('已核对 ','Checked ')+count+' / 3';
      if(count===3)metric('checklist_complete');
    }
    function asText(){
      return [name()+' · '+text('#take-name'),text('#take-example'),'',
        ...steps().map((line,i)=>(boxes[i].checked?'[x] ':'[ ] ')+line),
        '',t('公开练习链接','Public exercise link'),sampleURL(),'Andy · FreeKit'].join('\n');
    }
    function clearDraft(){
      get('error').textContent='';
      draftFields.forEach(el=>el.removeAttribute('aria-invalid'));
      get('out').hidden=true;
      get('note').textContent='';
    }
    function update(){
      const key=JSON.stringify([...current]);
      if(key!==previous){
        boxes.forEach(el=>el.checked=false);
        if(previous!==undefined)missing=false;
        previous=key;
      }
      clearDraft();
      open.textContent=t("生成交付核对表", "Make a review sheet")+'  ↓';
      const [title,body]=selection();
      get('name').textContent=title;
      get('example').textContent=body;
      get('type').textContent=name();
      get('scope').textContent=topic();
      const labels={
        back: t("↑ 返回任务", "↑ Back to task"),
        check: t("交付前核对", "Before you hand it over"),
        copy: t("复制记录", "Copy review"),
        save: t("下载 TXT", "Save TXT"),
        share: t("复制公开练习链接", "Copy exercise link"),
        safe: t("链接只打开公开示例，不含你的输入、勾选和咨询草稿。", "Links open a public example. Your inputs, checks and consultation draft stay private."),
        prepare: t("带着结果咨询 Andy", "Discuss your work with Andy"),
        fit: t("单次咨询前，先写清问题", "Plan a one-time consultation"),
        offer: t("如果还不确定下一步怎么做，可把目标和难点整理好，再到个人官网咨询。是否适合、费用、时长和交付范围由双方事先确认。", "If you need help deciding what to do next, prepare a question for Andy. Confirm fit, fees, duration and scope before booking."),
        privacy: t("这里只生成草稿，不联网提交。请隐去姓名、客户信息和内部数据。", "This draft stays on this page. Leave out names, client details and confidential data."),
        goal: t("你希望做出什么？（6–160 字）", "What do you want to achieve? (6–160 characters)"),
        issue: t("试过什么，卡在哪里？（6–160 字）", "What have you tried and where are you stuck? (6–160 characters)"),
        make: t("生成咨询草稿", "Prepare draft"),
        next: t("还未发送。复制后到官网选择单次咨询，粘贴到需求栏，确认再提交。", "Nothing has been sent. Copy the draft, select a one-time consultation on the Chinese form, paste it into the request field and review it before submitting."),
        copyNote: t("复制草稿", "Copy draft"),
        go: t("前往官网预约 ↗", "Open form (ZH) ↗")
      };
      sheet.querySelectorAll('[data-word]').forEach(el=>{el.textContent=labels[el.dataset.word]});
      steps().forEach((line,i)=>boxes[i].nextElementSibling.textContent=line);
      get('shared').hidden=!shared;
      get('shared').textContent=missing ?
        t('原示例已变更，已打开当前可用的练习。','That example has changed. You can use the current exercise instead.') :
        t('这是公开练习。请按你自己的情况核对。','This is a public exercise. Make your own checks below.');
      sum();
    }
    function reveal(focus){
      sheet.hidden=false;
      open.setAttribute('aria-expanded','true');
      if(focus){
        get('name').focus({preventScroll:true});
        sheet.scrollIntoView({block:'start'});
        metric('sheet_open');
      }
    }
    function begin(){
      metric('visit');
      if(shared||location.hash==='#take-home'){
        missing=shared && ([...current].some(([key,value])=>params.get(key)!==value) ||
          [...params.keys()].some(key=>!current.has(key)&&key!=='lang'&&key!=='via'&&!key.startsWith('utm_')));
        update();
        reveal(false);
        if(shared)metric('shared_open');
      }
    }
    open.addEventListener('click',()=>reveal(true));
    get('back').addEventListener('click',()=>{
      sheet.hidden=true;
      open.setAttribute('aria-expanded','false');
      open.focus({preventScroll:true});
      open.scrollIntoView({block:'center'});
    });
    boxes.forEach(box=>box.addEventListener('change',sum));
    async function copyHere(value,msg,event){
      await copy(value,msg);
      if(manual.open)return;
      metric(event);
      if(event==='result_copy' && boxes.every(b=>b.checked) && value===asText())metric('review_activated');
    }
    get('copy').addEventListener('click',()=>copyHere(asText(),t('已复制核对记录','Review copied'),'result_copy'));
    get('save').addEventListener('click',()=>{
      try{
        const temp=URL.createObjectURL(new Blob(['\uFEFF',asText()],{type:'text/plain;charset=utf-8'}));
        const file=document.createElement('a');
        file.download=edition+'-'+t('核对记录','review')+'.txt';
        file.href=temp;
        sheet.append(file);file.click();file.remove();
        setTimeout(()=>URL.revokeObjectURL(temp),4000);
        metric('download_requested');
        say(t('已请求下载。若未保存，请复制记录。','Download requested. You can also copy the review.'));
      }catch{say(t('浏览器无法下载，请使用复制。','Download unavailable. Use Copy instead.'))}
    });
    async function share(){
      await copyHere(sampleURL(),t('已复制公开示例链接','Public example link copied'),'share_link_copy');
    }
    get('share').addEventListener('click',share);
    get('ask').addEventListener('toggle',()=>{if(get('ask').open)metric('consult_open')});
    draftFields.forEach(field=>field.addEventListener('input',clearDraft));
    get('form').addEventListener('submit',e=>{
      e.preventDefault();
      clearDraft();
      const bad=draftFields.find(el=>el.value.trim().length<6);
      if(bad){
        bad.setAttribute('aria-invalid','true');
        get('error').textContent=t('请把目标和卡点各写满 6 个字符。','Use at least six characters each for your goal and obstacle.');
        bad.focus();
        return;
      }
      const [goal,issue]=draftFields.map(el=>el.value.trim());
      get('note').textContent=[t('希望单次咨询','One-time consultation request')+' · '+topic(),
        t('我用过的练习','Exercise')+' · '+name()+' / '+edition,
        t('入口','Source')+' · '+({example:t('分享练习','Public exercise'),freekit:'FreeKit',referral:t('外部链接','Referral'),direct:t('直接访问','Direct')})[origin],
        t('希望达成','Goal')+' · '+goal,t('目前的卡点','Obstacle')+' · '+issue,
        t('请先确认是否适合、时间和费用。','Please confirm fit, availability and fees first.')].join('\n');
      get('out').hidden=false;
      get('note').focus();
      metric('brief_ready');
    });
    get('copy-note').addEventListener('click',()=>copyHere(get('note').textContent,t('已复制，尚未发送','Copied. Nothing has been sent.'),'brief_copy'));
    get('consult').addEventListener('click',()=>metric('consult_form_open_requested'));
    return {begin,update,share};
  })();


  const title = document.title;
  const desc = one('meta[name="description"]');
  const summary = desc.content;
  function localize() {
    root.lang = t('zh-CN','en');
    lang.lang = t('en','zh-CN');
    lang.setAttribute('aria-label',t('EN · Switch to English','中文 · 切换到中文'));
    document.title = t(title,lang.dataset.title);
    desc.content = t(summary,lang.dataset.description);
    for (const key of ['title','description']) {
      const value = key==='title' ? document.title : desc.content;
      all('meta[property="og:'+key+'"],meta[name="twitter:'+key+'"]').forEach(el=>{el.content=value});
    }
    openMenu(false);
    all('[data-zh-label]').forEach(el => el.setAttribute('aria-label', t(el.dataset.zhLabel,el.dataset.enLabel)));
    renderTask();
  }
  lang.addEventListener('click', () => {
    english = !english;
    const code = t('zh','en');
    try { localStorage.setItem(langKey,code) } catch {}
    const url = new URL(location.href);
    if (url.searchParams.has('lang')) {
      url.searchParams.set('lang',code);
      try {history.replaceState(history.state,'',url)} catch {}
    }
    root.classList.toggle('show-source',!!one('.original-source') && scrollY > one('.colophon').offsetTop);
    localize();
  });
  localize();
  takeaway.begin();
  if (location.hash) requestAnimationFrame(() => {
    const id = location.hash.slice(1);
    showTarget(id);
    document.getElementById(id)?.scrollIntoView({block:'start',behavior:'instant'});
  });
})();
