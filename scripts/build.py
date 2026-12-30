#!/usr/bin/env python3
"""Deterministic static site + printable PDF from canonical JSON content.
No tracking, external CSS/JS, or remote network requests at runtime.
"""
from __future__ import annotations
import datetime as dt, html, json, shutil, sys
from pathlib import Path
from weasyprint import HTML, CSS
ROOT=Path(__file__).resolve().parents[1]
CH=json.loads((ROOT/'content/chapters.json').read_text(encoding='utf-8'))
PR=json.loads((ROOT/'content/prompts.json').read_text(encoding='utf-8'))
SO=json.loads((ROOT/'content/sources.json').read_text(encoding='utf-8'))
DATE='2026-11-14'; BASE='https://aipmandy.github.io/doubao-work-handbook/'
H=lambda x:html.escape(str(x),quote=True)

assert len(CH)>=20 and len(PR)>=30
assert len({x['id'] for x in CH})==len(CH)
assert len({x['id'] for x in PR})==len(PR)

def brandmark():
 return '''<span class="brandmark" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M15 39 30 20l19 20M26 39h20" stroke="white" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'''

def ui_site():
 nav=''.join(f'<a href="#ch{x["id"]}">{H(x["id"])} · {H(x["title"] )}</a>' for x in CH)
 chapters=[]
 for c in CH:
  sec=''.join(f'<h4>{H(a["heading"])}</h4><p>{H(a["text"])}</p>' for a in c['sections'])
  check=''.join(f'<li>{H(s)}</li>' for s in c['checks'])
  flags=''.join(f'<li>{H(s)}</li>' for s in c['redflags'])
  steps=''.join(f'<li>{H(s)}</li>' for s in c['steps'])
  link=f'<a class="source-link" href="{H(c["source"])}" target="_blank" rel="noopener noreferrer">查看官方参考来源 ↗</a>' if c.get('source') else ''
  chapters.append(f'''<article class="chapter" id="ch{c['id']}"><div class="chhead"><span class="ch-num">CH.{c['id']}</span><div><span class="section-overline">{H(c['kicker'])}</span><h3>{H(c['title'])}</h3></div></div><p class="ch-summary">{H(c['summary'])}</p><div class="step-list"><strong>直接照做：操作路径</strong><ol>{steps}</ol></div>{sec}<div class="checks"><div class="check-box"><strong>✓ 完成标准</strong><ul>{check}</ul></div><div class="check-box warning"><strong>! 常见风险</strong><ul>{flags}</ul></div></div>{link}</article>''')
 cards=[]
 cats=list(dict.fromkeys(x['category'] for x in PR))
 for p in PR:
  desc=H(p['goal']); cards.append(f'''<article class="prompt-card" data-category="{H(p['category'])}" data-prompt="{H(p['prompt'])}"><div class="cardtop"><span class="cat">{H(p['category'])}</span><span>{H(p['level'])} · {p['id']}</span></div><h3>{H(p['title'])}</h3><p>{desc}</p><div class="cardbottom"><span class="duration">建议预留 {p['minutes']} 分钟复核</span><button class="outlinebtn copy-prompt" type="button" aria-label="复制模板 ↗ · {H(p['title'])}">复制模板 ↗</button></div></article>''')
 cat_buttons=''.join(f'<button type="button" class="tab" data-cat="{H(c)}" aria-pressed="false">{H(c)}</button>' for c in cats)
 source_html=''.join(f'<li><a href="{H(s["url"])}" target="_blank" rel="noopener noreferrer">{H(s["name"])}</a><small> · {H(s["publisher"])} / {H(s["date"])}</small></li>' for s in SO)
 icon=brandmark()
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="用模拟会议、周报与竞品资料练习给豆包工作写任务。可编辑委托书、32 个工作模板、23 章教程与免费 PDF。"><meta name="author" content="AI酋长Andy / 星觉科技"><meta name="theme-color" content="#ffffff"><meta property="og:type" content="website"><meta property="og:title" content="豆包工作实战手册 · 从会议纪要到行动表｜Andy"><meta property="og:description" content="用模拟会议、周报与竞品资料练习给豆包工作写任务。可编辑委托书、32 个工作模板、23 章教程与免费 PDF。"><meta property="og:url" content="{BASE}"><meta property="og:image" content="https://aipmandy.github.io/doubao-work-handbook/assets/social-preview.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://aipmandy.github.io/doubao-work-handbook/assets/social-preview.png"><link rel="canonical" href="{BASE}"><link rel="alternate" type="text/plain" href="{BASE}llms.txt" title="豆包工作实战攻略 · AI 阅读指南"><title>豆包工作实战手册 · 从会议纪要到行动表｜Andy</title><link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css"><script src="assets/app.js" defer></script><script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@type':'TechArticle','headline':'豆包工作保姆级实战攻略','author':{'@type':'Person','name':'AI酋长Andy','url':'https://metaver.vip/'},'datePublished':DATE,'dateModified':DATE,'inLanguage':'zh-CN','url':BASE,'publisher':{'@type':'Organization','name':'星觉科技','url':'https://www.a6no1.cn/'}},ensure_ascii=False)}</script><meta property="og:image:alt" content="豆包工作实战手册 · 从会议纪要到行动表｜Andy">
<meta property="og:locale" content="zh_CN">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:title" content="豆包工作实战手册 · 从会议纪要到行动表｜Andy">
<meta name="twitter:description" content="用模拟会议、周报与竞品资料练习给豆包工作写任务。可编辑委托书、32 个工作模板、23 章教程与免费 PDF。">
<style>
html:has(#worked-example:target){{scroll-behavior:auto}}
#worked-example{{background:var(--sheet);color:var(--type);font-family:var(--bodyface);scroll-margin-top:1rem;overflow-wrap:anywhere}}
#worked-example .book-in{{padding-block:clamp(22px,3vw,38px);border-top:1px solid var(--hair);border-bottom:1px solid var(--hair)}}
#worked-example h2{{color:inherit;margin:0 0 .5em;font:600 clamp(19px,2vw,25px)/1.4 var(--bookface);letter-spacing:-.01em}}
#worked-example p{{margin:.45em 0 0;max-width:76ch;font:400 16px/1.7 var(--bodyface);color:inherit}}
#worked-example .example-note{{font-size:14px;color:var(--book-muted)}}
#worked-example details{{background:transparent;color:inherit;border:0;margin:6px 0 0;padding:0;box-shadow:none}}
#worked-example summary,#worked-example a{{font:600 14px/1.45 var(--bodyface);color:var(--inkmark);cursor:pointer}}
#worked-example summary{{display:list-item;min-height:44px;padding:12px 0;list-style:revert}}
#worked-example summary::after{{content:none}}
#worked-example .example-refs{{display:flex;gap:0 24px;flex-wrap:wrap;margin-top:8px}}
#worked-example a{{display:inline-flex;align-items:center;min-height:44px;text-decoration:underline;text-underline-offset:4px}}
#worked-example :focus-visible{{outline:2px solid currentColor;outline-offset:3px}}
</style>
<style>
#calculator .calcform[hidden]{{display:none}}
#calculator .calc-output{{min-width:0;overflow-wrap:anywhere}}
#calculator #calc-message:empty{{display:none}}
#calculator #calc-message{{font-size:15px;color:#ffe2c9}}
#calculator input[aria-invalid=true]{{border-color:#ffbd9b}}
#calculator input:focus-visible{{outline:2px solid #ffedc4;outline-offset:3px}}
</style>
</head><body>
<a class="book-skip" href="#start"><span class="cn-text" lang="zh-CN">跳到正文</span><span class="en-text" lang="en">Skip to content</span></a>
<header class="book-bar">
  <div class="book-in">
    <a class="book-brand" href="#top"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><rect x="3" y="2" width="15" height="19" rx="3"/><path d="M7 7h7m-7 4h5m-5 5h3m3 1 2.5 2.5L22 13"/></svg><span class="cn-text" lang="zh-CN">豆包工作手册</span><span class="en-text" lang="en">Doubao Work</span></a>
    <nav class="book-links" data-zh-label="主导航" data-en-label="Main navigation" aria-label="主导航"><a href="#quick"><span class="cn-text" lang="zh-CN">新手入门</span><span class="en-text" lang="en">Start (ZH)</span></a><a href="#builder"><span class="cn-text" lang="zh-CN">写委托书</span><span class="en-text" lang="en">Brief (ZH)</span></a><a href="#prompts"><span class="cn-text" lang="zh-CN">32 个模板</span><span class="en-text" lang="en">Templates (ZH)</span></a><a href="#chapters"><span class="cn-text" lang="zh-CN">完整教程</span><span class="en-text" lang="en">Guide (ZH)</span></a><a href="#calculator"><span class="cn-text" lang="zh-CN">算效率</span><span class="en-text" lang="en">Time (ZH)</span></a><a class="en-text" lang="en" href="#field-index">Task templates</a>
      <a class="en-text" lang="en" href="#exercises">Exercises</a>
      <a class="en-text" lang="en" href="#edition">Chinese edition</a>
      <a class="en-text" lang="en" href="#andy-links">Contact</a></nav>
    <div class="book-utilities">

      <button class="book-lang" type="button" data-title="Doubao Work · A practical guide to office tasks" data-description="Turn notes into action lists, prepare weekly reports or compare product documents. Preview a sample and copy a ready-to-edit brief." lang="en" aria-label="EN · Switch to English"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg><span class="cn-text" lang="zh-CN">EN</span><span class="en-text" lang="en">中文</span></button>
      <button class="book-menu" id="menu-toggle" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="site-nav"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M3 7h18M3 12h18M3 17h18"/></svg></button>
    </div>
  </div>
  <nav class="book-more" id="site-nav" data-zh-label="手机导航" data-en-label="Mobile navigation" aria-label="手机导航" hidden><a href="#quick"><span class="cn-text" lang="zh-CN">新手入门</span><span class="en-text" lang="en">Start (ZH)</span></a><a href="#builder"><span class="cn-text" lang="zh-CN">写委托书</span><span class="en-text" lang="en">Brief (ZH)</span></a><a href="#prompts"><span class="cn-text" lang="zh-CN">32 个模板</span><span class="en-text" lang="en">Templates (ZH)</span></a><a href="#chapters"><span class="cn-text" lang="zh-CN">完整教程</span><span class="en-text" lang="en">Guide (ZH)</span></a><a href="#calculator"><span class="cn-text" lang="zh-CN">算效率</span><span class="en-text" lang="en">Time (ZH)</span></a><a class="en-text" lang="en" href="#field-index">Task templates</a>
      <a class="en-text" lang="en" href="#exercises">Exercises</a>
      <a class="en-text" lang="en" href="#edition">Chinese edition</a>
      <a class="en-text" lang="en" href="#andy-links">Contact</a>
    <a href="downloads/doubao-work-handbook.pdf" download><span class="cn-text" lang="zh-CN">下载中文 PDF</span><span class="en-text" lang="en">Download PDF (Chinese)</span></a>
    <a href="https://github.com/AIPMAndy/doubao-work-handbook" target="_blank" rel="noopener noreferrer">GitHub</a>
  </nav>
</header>
<div class="book-pop" role="status" aria-live="polite"></div>
<dialog class="manual-copy" aria-labelledby="copy-title">
  <form method="dialog"><p id="copy-title"><span class="cn-text" lang="zh-CN">浏览器无法自动复制。已选中文字，长按或按 ⌘/Ctrl + C 复制。</span><span class="en-text" lang="en">Automatic copy is unavailable. Press and hold, or use ⌘/Ctrl + C to copy the selection.</span></p>
  <textarea readonly data-zh-label="手动复制内容" data-en-label="Text to copy" aria-label="手动复制内容"></textarea><button class="action"><span class="cn-text" lang="zh-CN">完成</span><span class="en-text" lang="en">Done</span></button></form>
</dialog>
<div id="toast" class="toast" role="status" aria-live="polite"></div><main id="start">
  <section class="desk" id="top" aria-labelledby="hero-title">
    <div class="book-in">
   <div class="paper-title">
     <div><p class="folio"><span class="cn-text" lang="zh-CN">豆包工作　/　非官方实战手册</span><span class="en-text" lang="en">DOUBAO WORK　/　INDEPENDENT GUIDE</span></p>
       <h1 id="hero-title"><span class="cn-text" lang="zh-CN">从一份<em>工作样稿</em>开始</span><span class="en-text" lang="en">Start with <em>a draft</em></span></h1></div>
     <div class="run"><a class="action" href="#quick"><span class="cn-text" lang="zh-CN">第一次使用</span><span class="en-text" lang="en">Get started (ZH)</span><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></a><a class="ghost" href="downloads/doubao-work-handbook.pdf" download><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 16v4h16v-4M12 3v12m-5-5 5 5 5-5"/></svg><span class="cn-text" lang="zh-CN">下载 PDF</span><span class="en-text" lang="en">PDF (ZH)</span></a></div>
   </div>
   <div class="paper-desk">
     <div class="paper-select">
       <h2><span class="cn-text" lang="zh-CN">今天要做什么？</span><span class="en-text" lang="en">What do you need?</span></h2>
       <div class="choices docs-switch"><button type="button" aria-pressed="true"><span class="cn-text" lang="zh-CN">会议纪要</span><span class="en-text" lang="en">Meeting notes</span></button><button type="button" aria-pressed="false"><span class="cn-text" lang="zh-CN">项目周报</span><span class="en-text" lang="en">Weekly report</span></button><button type="button" aria-pressed="false"><span class="cn-text" lang="zh-CN">竞品研究</span><span class="en-text" lang="en">Research</span></button></div>
       <p><span class="cn-text" lang="zh-CN">教学模拟 · 仅预览示例，不上传文件。</span><span class="en-text" lang="en">Illustrative examples. Nothing is uploaded.</span></p>
     </div>
     <div class="paper-preview">
       <div class="page-corner" aria-hidden="true"></div>
       <div class="paper-content" aria-live="polite">
         <div class="paper-head"><b id="sheet-kind"></b><span>DOC <span id="sheet-no">01</span> / 03</span></div>
         <p id="sheet-brief"></p>
         <ul><li><span></span><b></b></li><li><span></span><b></b></li><li><span></span><b></b></li></ul>
       </div>
       <div class="paper-controls">
         <button type="button" id="use-sheet" class="action"><span class="cn-text" lang="zh-CN">用这份样稿写任务</span><span class="en-text" lang="en">Use draft (ZH)</span><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></button>
         <button type="button" id="copy-sheet"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg><span class="cn-text" lang="zh-CN">复制指令</span><span class="en-text" lang="en">Copy prompt</span></button>
       </div>
     </div>
   </div>
</div>
  </section>
  <section id="take-home" aria-labelledby="take-name" hidden>
    <div class="book-in">
      <p id="take-shared" hidden></p>
      <div class="take-layout">
        <div class="take-intro">
          <div class="take-edition"><span id="take-type"></span><span aria-hidden="true"> / </span>ANDY</div>
          <h2 id="take-name" tabindex="-1"></h2>
          <p id="take-example"></p>
          <button id="take-back" type="button" data-word="back"></button>
        </div>
        <div class="take-work">
          <div class="take-row"><h3 data-word="check"></h3><span role="status" id="take-progress"></span></div>
          <div class="take-checks">
            <label><input type="checkbox"><span></span></label>
            <label><input type="checkbox"><span></span></label>
            <label><input type="checkbox"><span></span></label>
          </div>
          <div class="take-actions">
            <button type="button" id="take-copy" class="take-main" data-word="copy"></button>
            <button type="button" id="take-save" data-word="save"></button>
            <button type="button" id="take-share" aria-describedby="take-safe" data-word="share"></button>
          </div>
          <p id="take-safe" data-word="safe"></p>
        </div>
      </div>
      <details id="take-ask">
        <summary><span data-word="prepare"></span><span id="take-scope"></span></summary>
        <div class="take-layout">
          <div class="take-info">
            <h3 data-word="fit"></h3>
            <p data-word="offer"></p>
            <p data-word="privacy"></p>
          </div>
          <form id="take-form" method="dialog" novalidate autocomplete="off">
            <label for="take-goal" data-word="goal"></label>
            <textarea id="take-goal" rows="2" required minlength="6" maxlength="160" aria-describedby="take-error"></textarea>
            <label for="take-issue" data-word="issue"></label>
            <textarea id="take-issue" rows="2" required minlength="6" maxlength="160" aria-describedby="take-error"></textarea>
            <p id="take-error" role="alert"></p>
            <button type="submit" class="take-main" data-word="make"></button>
            <div id="take-out" hidden>
              <p id="take-note" tabindex="-1"></p>
              <p data-word="next"></p>
              <div class="take-actions">
                <button type="button" id="take-copy-note" data-word="copyNote"></button>
                <a id="take-consult" href="https://metaver.vip/services#consult" target="_blank" rel="noopener noreferrer" data-word="go"></a>
              </div>
            </div>
          </form>
        </div>
      </details>
    </div>
  </section>
  <div class="colophon" id="andy-links">
    <div class="book-in">
      <span class="byline"><b>Andy</b> <span class="cn-text" lang="zh-CN">独立编写</span><span class="en-text" lang="en">Independent guide</span></span>
      <button class="book-wechat" type="button"><span class="cn-text" lang="zh-CN">微信 AIPMAndy</span><span class="en-text" lang="en">WeChat AIPMAndy</span> <svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> <span class="cn-text" lang="zh-CN">复制</span><span class="en-text" lang="en">Copy</span></button>
      <a href="https://x.com/AIPMAndy" target="_blank" rel="noopener noreferrer">X @AIPMAndy ↗</a>
      <a href="https://metaver.vip/" target="_blank" rel="noopener noreferrer"><span class="cn-text" lang="zh-CN">个人官网</span><span class="en-text" lang="en">Andy’s site</span> ↗</a>
      <a href="https://www.a6no1.cn/" target="_blank" rel="noopener noreferrer"><span class="cn-text" lang="zh-CN">公司官网</span><span class="en-text" lang="en">Company</span> ↗</a>
      <a href="https://github.com/AIPMAndy/doubao-work-handbook" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
      <button type="button" class="book-share"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M9 15l6-6M7 10l-3 3a5 5 0 0 0 7 7l3-3m-4-10 3-3a5 5 0 0 1 7 7l-3 3"/></svg><span class="cn-text" lang="zh-CN">分享链接</span><span class="en-text" lang="en">Share</span></button>
    </div>
  </div>
  <section id="worked-example" tabindex="-1">
    <div class="book-in">
      <div class="cn-text" lang="zh-CN" itemscope itemtype="https://schema.org/Question">
        <h2 itemprop="name">会议纪要没写负责人，行动表怎么填？</h2>
        <div itemprop="suggestedAnswer" itemscope itemtype="https://schema.org/Answer">
          <p itemprop="text">提纲由 Maya 负责，期限是周五。核对数字的负责人和期限均待确认。</p>
          <p class="example-note">逐项保留原话，向主持人确认缺项。不要把上一项的期限套给下一项，也不要发送提醒。</p>
        </div>
        <details><summary>查看模拟输入与出处</summary>
          <p itemprop="text">会议原话是“Maya 周五前发提纲。还需要有人核对数字。”</p>
          <div class="example-refs"><a itemprop="citation" href="?lang=zh#quick">入门练习 · 另一份会议记录</a><a itemprop="citation" href="examples/meeting-demo.md">查看原文</a><a itemprop="citation" href="?lang=en#practice-check">试做英文原题</a><a href="llms.txt">AI 导读</a></div>
          <p class="example-note">互动原题需要启用脚本。也可直接按以上样例复核，无需登录。</p>
        </details>
      </div>
      <div class="en-text" lang="en" itemscope itemtype="https://schema.org/Question">
        <h2 itemprop="name">Who owns an action if the meeting notes never say?</h2>
        <div itemprop="suggestedAnswer" itemscope itemtype="https://schema.org/Answer">
          <p itemprop="text">Maya owns the outline due Friday. The figures check has no assigned owner or deadline.</p>
          <p class="example-note">Keep the source quote and ask the chair to confirm both missing fields. Do not carry over Friday or send reminders.</p>
        </div>
        <details><summary>Sample inputs and sources</summary>
          <p itemprop="text">“Maya will send the outline by Friday. We also need someone to check the figures.”</p>
          <div class="example-refs"><a itemprop="citation" href="?lang=zh#quick">Another meeting example (ZH)</a><a itemprop="citation" href="examples/meeting-demo.md">Source notes (ZH)</a><a itemprop="citation" href="?lang=en#practice-check">Check your answer</a><a href="llms.txt">AI reading guide</a></div>
          <p class="example-note">The interactive check requires JavaScript. You can also verify the example above by hand.</p>
        </details>
      </div>
    </div>
  </section>
  <section class="lessons-en en-text" lang="en" id="field-index">
      <div class="book-in">
        <div>
          <div class="folio">ENGLISH EDITION</div><h2>Task templates</h2>
          <label for="index-search">Search templates</label>
          <div class="query-row"><input id="index-search" type="search" autocomplete="off" placeholder="Try meeting or report"><button type="button" id="index-clear">Clear</button></div>
          <span role="status" id="index-tally"></span>
          <a class="try-check" href="#practice-check">Try it here · Turn notes into actions ↓</a>
        </div>
        <div><div id="index-results"></div><button id="index-more" type="button" hidden>Show all</button></div>
      </div>
    </section>
  <section class="lessons-en en-text" lang="en" id="exercises">
        <div class="book-in"><div class="folio">PRACTICE NOTES / ANDY</div><h2>A practical office workflow</h2><section class="quiz-box" id="practice-check" tabindex="-1" aria-labelledby="check-title">
          <div>
            <div class="folio">INTERACTIVE EXERCISE</div>
            <h3 id="check-title">Turn notes into actions</h3>
            <p>Draft an action list from this fictional meeting. Keep unknown details explicit and leave reminders unsent.</p><span class="example-lines">“Maya will send the outline by Friday. We also need someone to check the figures.”</span>
            <p class="hint">Only record a name or deadline if the notes support it.</p>
          </div>
          <form autocomplete="off" method="dialog" aria-labelledby="check-title">
            <label>When is the outline due?<select name="due" required><option value="">Choose an answer</option><option value="0">Thursday</option><option value="1">Friday</option><option value="2">No deadline</option></select></label><label>Who checks the figures?<select name="owner" required><option value="">Choose an answer</option><option value="0">Maya</option><option value="1">Unassigned</option></select></label><label>When is that check due?<select name="figures" required><option value="">Choose an answer</option><option value="0">Friday</option><option value="1">No deadline</option></select></label>
            <div class="answer"><button class="action" type="submit">Check answer</button><button type="reset">Start over</button></div>
            <p class="feedback" role="status" aria-live="polite" aria-atomic="true"></p>
            <div><a class="to-index" href="#field-index">↑ Back to English index</a></div>
          </form>
        </section>
        <article class="practice">
          <div><span class="folio">01</span><h3>Create an action list</h3></div>
          <div><p>Use a fictional meeting note. Pull out commitments, owners, deadlines and the sentence that supports each row. Leave missing owners unassigned and do not send any reminders.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#quick">Read in Chinese ↗</a></article>
<article class="practice">
          <div><span class="folio">02</span><h3>Write a clear brief</h3></div>
          <div><p>State the goal, reviewer, permitted inputs, limits, execution steps, output format, quality check and approval points. Ask for a draft and a separate list of unresolved questions.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#builder">Read in Chinese ↗</a></article>
<article class="practice">
          <div><span class="folio">03</span><h3>Compare two reports</h3></div>
          <div><p>Take two fictional reports covering the same dates. Match the units and definitions before calculating any change. Include a column with the original source for every figure.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#prompts">Read in Chinese ↗</a></article>
<article class="practice">
          <div><span class="folio">04</span><h3>Count review time</h3></div>
          <div><p>Measure the manual task, then time setup, waiting, review and rework. Subtract all four costs from the original time and repeat on a second example before drawing a conclusion.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#calculator">Read in Chinese ↗</a></article>
<a href="#field-index" class="end-index">↑ Back to English index</a>
</div>
      </section>
      <div id="edition" class="source-nag en-text" lang="en">
        <div class="book-in"><p>The full reference, original exercises and PDF are in Chinese. <a href="llms.txt">Plain-text guide for AI</a></p><a href="#quick">Open Chinese reference <svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></a></div>
      </div>
  <div class="original-source" lang="zh-CN">
    <div class="read-return en-text" lang="en"><span>Chinese original</span><a href="#field-index">↑ English index</a></div>
<section class="section" id="quick"><div class="wrap"><div class="section-overline">QUICK START / START SMALL</div><h2 class="section-title">从一件真实可交付的小事开始</h2><p class="section-sub">先拿“模拟会议纪要→行动表”练手。完成后再考虑本地自动化、飞书授权、多工作伙伴；别倒过来。</p><div class="path-grid"><div class="path"><b>01 / 认准入口 <span class="arrow">↗</span></b><h3>选择豆包工作</h3><p><a href="https://www.doubao.com/work" target="_blank" rel="noopener noreferrer">打开豆包工作官方入口</a>。优先用个人账号和模拟材料完成首测，飞书账号适用于已有授权的企业环境。</p></div><div class="path"><b>02 / 复制第一条任务 <span class="arrow">↗</span></b><h3>用模拟纪要验证</h3><p>从 <a href="examples/meeting-demo.md" download>示例会议记录</a> 开始，先要求“给计划、列来源、不编造负责人和日期”。</p></div><div class="path"><b>03 / 验收与复用 <span class="arrow">↗</span></b><h3>让结果真正可用</h3><p>按 <a href="templates/acceptance-checklist.csv" download>验收清单</a> 核对输出，把成功方法保存为可迁移任务协议。</p></div></div></div></section>
<section class="section alt" id="builder"><div class="wrap"><div class="section-overline">TASK BRIEF GENERATOR</div><h2 class="section-title">帮你把一句话，变成完整任务委托书</h2><p class="section-sub">不用注册，输入留在当前浏览器页面；点击复制后粘贴到豆包工作。外部发送、生产数据操作始终需你确认。</p><div class="feature-split"><div class="info-panel"><h3>执行前先把 8 件事说清楚</h3><p>先定义可验收结果，再让工具思考如何做到。未授权的能力不要假设。</p><ol class="steps"><li>任务目标与交付对象</li><li>可以使用的材料与来源</li><li>时效、风险与操作边界</li><li>输出格式与验收清单</li></ol><div class="note">第一性原理 × 五步法：质疑 → 删除 → 简化 → 提速 → 最后自动化。</div></div><div class="builder"><h3>任务协议生成器</h3><div class="formfield"><label for="goal">要完成什么？</label><input id="goal" value="把 1 份会议纪要整理成可执行的行动表" autocomplete="off"></div><div class="formfield"><label for="audience">谁来验收？</label><input id="audience" value="项目负责人" autocomplete="off"></div><div class="formfield"><label for="materials">允许使用的材料</label><input id="materials" value="我上传的模拟会议记录，仅此文件" autocomplete="off"></div><div class="formfield"><label for="deliverable">希望交付的格式</label><input id="deliverable" value="Markdown 行动表，含负责人、截止时间、原文证据" autocomplete="off"></div><div class="formfield"><label for="limitations">不允许做的事</label><textarea id="limitations">不修改原文件；不臆测未说明的日期和负责人；不发送消息。</textarea></div><div class="formfield"><label>生成的任务指令</label><div class="preview" id="task-preview" tabindex="0" aria-label="任务委托书预览"></div></div><div class="button-row"><button id="copy-task" class="button" type="button">复制完整指令</button><button id="download-task" class="outlinebtn" type="button">导出 Markdown ↓</button></div><p class="inline-tip">无需后端、不采集输入、不自动发送。请勿输入敏感信息。</p></div></div></div></section>
<section class="section" id="prompts"><div class="wrap"><div class="section-overline">PROMPT LIBRARY / OPEN</div><h2 class="section-title">32 个可以直接复制的工作模板</h2><p class="section-sub">每个模板都包含目标、输入、执行、交付、验收与禁止事项。点击“复制模板”即可用于你的真实工作，但操作前仍需补充授权材料。</p><div class="toolbar"><input class="search" type="search" id="prompt-search" aria-label="搜索模板" placeholder="搜索任务或场景：会议 / PPT / 飞书 / 获客…"><span class="count" id="prompt-count"></span></div><div class="tabs"><button type="button" class="tab" data-cat="全部" aria-pressed="true">全部</button>{cat_buttons}</div><div class="cards" style="margin-top:20px">{''.join(cards)}</div><p id="no-results" class="empty" hidden>没有符合条件的模板，请换关键词。</p></div></section>
<section class="section alt" id="chapters"><div class="wrap"><div class="section-overline">COMPLETE HANDBOOK / FREE TO READ</div><h2 class="section-title">完整保姆级教程 · 23 章</h2><p class="section-sub">从安装、授权到企业协作和跨工具资产迁移。网页保留全部正文，不必下载 PDF 才能阅读。</p><div class="chapters-layout"><nav class="chapter-nav" aria-label="章节目录"><h3>目录 / CHAPTERS</h3>{nav}</nav><div>{''.join(chapters)}</div></div></div></section>
<section class="section" id="calculator"><div class="wrap"><div class="section-overline">NET TIME SAVED</div><h2 class="section-title">AI 不一定省时，先把账算明白</h2><p class="section-sub">把设置、等待、审核与返工全部计算进去。这里只是用户输入的数学估算，不是实际付费转化或商业收益。</p><div class="calc"><div><h3>任务效率核算器</h3><p>填入你自己测过的数据，给真实工作流做取舍。</p><p id="calc-static">默认示例为 50 − 5 − 8 − 12 − 4 = 21 分钟，每月 8 次。启用脚本后可调整各项。</p><div class="calcform" hidden><div><label for="manual">人工独立完成 / 分钟</label><input id="manual" type="number" min="0" required aria-describedby="calc-message" value="50"></div><div><label for="setup">准备提示词 / 分钟</label><input id="setup" type="number" min="0" required aria-describedby="calc-message" value="5"></div><div><label for="wait">AI 等待 / 分钟</label><input id="wait" type="number" min="0" required aria-describedby="calc-message" value="8"></div><div><label for="review">人工复核 / 分钟</label><input id="review" type="number" min="0" required aria-describedby="calc-message" value="12"></div><div><label for="rework">返工 / 分钟</label><input id="rework" type="number" min="0" required aria-describedby="calc-message" value="4"></div><div><label for="repeat">每月重复次数</label><input id="repeat" type="number" min="0" required aria-describedby="calc-message" value="8"></div></div></div><div class="calc-output" aria-live="polite" aria-atomic="true"><p id="calc-message"></p><span>单次净节省时间 / 可能为负</span><strong id="calc-result">+21 分钟</strong><p id="calc-month">每月 8 次：2.8 小时</p><div class="note">建议先用 5 次同类任务取样，不要拿一次演示推断稳定效果。质量不达标时，时间节省不等于真正的效率提升。</div></div></div></div></section>
<section class="section alt" id="trust"><div class="wrap"><div class="section-overline">BOUNDARIES / EVIDENCE</div><h2 class="section-title">关于这个项目，你需要知道的边界</h2><div class="quality"><div class="quality-card"><span class="section-overline">01 / 非官方</span><h3>独立开源，不冒充官方</h3><p>教程和示意界面由星觉科技独立制作；与豆包、字节跳动、飞书无官方授权或背书关系。产品入口、logo 和截图以官方为准。</p></div><div class="quality-card"><span class="section-overline">02 / 可验证</span><h3>区分事实与演示</h3><p>公开功能依据官方文章；模拟 CSV、练习数据与示例提示词是教学材料，不能当成客户端真实运行证明或本人商业成果。</p></div><div class="quality-card"><span class="section-overline">03 / 资产可迁移</span><h3>不被单一平台锁定</h3><p>交付 Markdown、CSV、技能文档与验收协议。特定飞书授权、连接器和云环境不能保证无损迁移。</p></div></div><div style="margin-top:35px;background:#fff;border:1px solid var(--line);padding:24px;border-radius:16px"><h3 style="margin:0 0 10px">关键依据与更新时间</h3><p style="font-size:12px;color:#64748b">资料核验日期：{DATE}。功能/资费/活动及入口变化请看官方实时页面。</p><ul style="line-height:2.1;font-size:12px;color:#44608a">{source_html}</ul></div></div></section></div>
</main>
<footer lang="zh-CN" class="book-end brand-footer" id="contact"><div class="wrap"><div class="footgrid"><div><div class="section-overline" style="color:#93c5ff">MADE TO BE USED, NOT TO BE SOLD</div><h2>把方法开源，<br>把结果留给用户。</h2><p>AI酋长Andy · 流量 AI 联合创始人、星觉 AI 创始人。星觉科技，北京。持续探索企业 AI 获客、个人 IP 与高管 AI 成长。教程免费，不加微信也能完整阅读。</p><div class="social"><button type="button" data-copy="AIPMAndy">复制微信 AIPMAndy ⧉</button><a href="https://metaver.vip/" target="_blank" rel="noopener noreferrer">个人官网 ↗</a><a href="https://www.a6no1.cn/" target="_blank" rel="noopener noreferrer">星觉科技公司官网 ↗</a></div></div><div class="foot-links"><div><b>开始实操</b><a href="#quick">10 分钟练习</a><a href="#builder">任务协议生成器</a><a href="#prompts">32 个任务模板</a><a href="downloads/doubao-work-handbook.pdf">免费完整版 PDF</a><a href="llms.txt">AI 阅读指南（纯文本）</a></div><div><b>来源与项目</b><a href="https://www.doubao.com/work" target="_blank" rel="noopener noreferrer">豆包工作官方入口</a><a href="https://github.com/AIPMAndy/doubao-work-handbook" target="_blank" rel="noopener noreferrer">GitHub 开源源码</a><a href="https://metaver.vip/services" target="_blank" rel="noopener noreferrer">个人/企业服务介绍</a><a href="https://www.a6no1.cn/" target="_blank" rel="noopener noreferrer">公司官网</a></div></div></div><div class="bottomline"><span>© 2026 AI酋长Andy / 星觉科技 · 微信 AIPMAndy</span><span>独立第三方教程 · 非豆包/字节跳动/飞书官方 · 更新时间 {DATE}</span></div></div></footer></body></html>'''

def print_html():
 toc=''.join(f'<li><a href="#pdf-ch{c["id"]}"><span>{H(c["id"])} / {H(c["title"])}</span><span class="toc-page"></span></a></li>' for c in CH)
 section=[]
 for c in CH:
  steps=''.join(f'<li>{H(s)}</li>' for s in c['steps'])
  sections=''.join(f'<h3>{H(s["heading"])}</h3><p>{H(s["text"])}</p>' for s in c['sections'])
  checks=''.join(f'<li>{H(s)}</li>' for s in c['checks'])
  flags=''.join(f'<li>{H(s)}</li>' for s in c['redflags'])
  source=f'<p class="source-ref">官方参考：<a href="{H(c["source"])}">{H(c["source"])}</a></p>' if c.get('source') else ''
  section.append(f'<section class="print-chapter" id="pdf-ch{c["id"]}"><div class="chapter-kicker">{H(c["kicker"])}</div><h2><span>{c["id"]}</span> {H(c["title"])}</h2><p class="chapter-intro">{H(c["summary"])}</p><div class="step-panel"><div class="box-eyebrow">STEP BY STEP / 操作路径</div><ol>{steps}</ol></div>{sections}<div class="endcheck"><div><b>交付验收</b><ul>{checks}</ul></div><div><b>常见风险</b><ul>{flags}</ul></div></div>{source}</section>')
 ppages=[]
 for p in PR:
  ppages.append(f'''<article class="print-prompt"><div class="prompt-line"><span class="prompt-id">{p['id']} / {H(p['category'])}</span><span class="prompt-time">{H(p['level'])} · 约 {p['minutes']} 分钟</span></div><h3>{H(p['title'])}</h3><p class="prompt-goal">{H(p['goal'])}</p><dl><dt>输入材料</dt><dd>{H(p['inputs'])}</dd><dt>执行方法</dt><dd>{H(p['execution'])}</dd><dt>交付格式</dt><dd>{H(p['deliverable'])}</dd><dt>验收标准</dt><dd>{H(p['accept'])}</dd><dt>权限边界</dt><dd>{H(p['guard'])}</dd></dl><p class="prompt-rubric">复制完整可执行指令：见网站模板库或仓库 content/prompts.json。开始前补齐实际授权材料与验收人。</p></article>''')
 refs=''.join(f'<li><b>{H(s["name"])}</b> <span>{H(s["publisher"])} · {H(s["date"])}</span><br><a href="{H(s["url"])}">{H(s["url"])}</a></li>' for s in SO)
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>豆包工作保姆级实战攻略 · AI酋长Andy</title><style>{(ROOT/'assets/print.css').read_text(encoding='utf-8')}</style></head><body>
<section class="cover"><div class="cover-rule"><span>AI CHIEF ANDY / OPEN SOURCE KNOWLEDGE SERIES</span><span>EDITION 01 · 2026.11</span></div><div class="cover-circle c1"></div><div class="cover-circle c2"></div><div class="cover-center"><div class="cover-kicker">从零上手豆包工作 · 面向真实办公交付</div><h1>从会问，<br>到会把<strong>工作做完。</strong></h1><div class="cover-en">DOUBAO WORK<br>THE PRACTICAL PLAYBOOK</div><div class="cover-desc">23 章完整教程 · 32 个任务模板 · 飞书协作 / 电脑执行 / 技能 / 伙伴 / 定时任务 / 企业实战</div></div><div class="cover-bottom"><div>AI酋长Andy / 星觉科技<br><small>独立开源出版物 · 非字节跳动或飞书官方资料</small></div><div>个人官网 <a href="https://metaver.vip/">metaver.vip</a><br>公司官网 <a href="https://www.a6no1.cn/">www.a6no1.cn</a><br>微信 <b>AIPMAndy</b></div></div></section>
<section class="frontmatter"><div class="section-kicker">EDITOR'S NOTE</div><h2>这不是一本功能说明书。</h2><p>普通人不缺 AI 功能列表，缺的是：什么任务值得委托、如何安全授权、怎么一次拿到可编辑的交付物、怎样知道 AI 没有编造，以及如何把成功方法保存在自己手里。</p><p>本书从“做成一件小事”出发。先拿模拟会议纪要练习，再进入文档/PPT、数据、飞书权限、本地电脑与自动化，最后讨论企业获客、职业发展和跨平台迁移。</p><div class="promise"><div><strong>01</strong><b>提供原始可复制模板</b><span>每一章都有操作步骤、完成标准和常见风险。</span></div><div><strong>02</strong><b>不编造案例或效益</b><span>演示数据全部标注“教学模拟”，实际结果需要实测。</span></div><div><strong>03</strong><b>阅读不强制留资</b><span>网页与 PDF 免费公开；联系作者完全自愿。</span></div></div><p class="preface-small">版本日期：{DATE} · 原始发布资料见末尾“来源与使用边界”。官方功能、额度和政策会改变，务必以当前产品与企业权限为准。</p><div class="contactline"><b>作者 / AI酋长Andy</b><br>微信 <b>AIPMAndy</b> · <a href="https://metaver.vip/">个人官网</a> · <a href="https://www.a6no1.cn/">星觉科技公司官网</a> · <a href="https://www.doubao.com/work">豆包工作官方入口</a></div></section>
<section class="contents"><div class="section-kicker">CONTENTS / 目录</div><h2>从零开始，按工作流学习</h2><p>建议顺序：01–04 打基础，05–15 学执行，16–22 连接业务，23 负责长期维护。</p><ol>{toc}</ol></section>
{''.join(section)}
<section class="prompt-intro"><div class="section-kicker">APPENDIX 01 / PROMPT LIBRARY</div><h2>32 个场景化任务模板</h2><p>这些不是“万能咒语”。每个模板明确目标、输入、执行、交付、验收和权限边界。实际使用时，替换成经过授权的个人或企业素材。</p><div class="side-note">以下为精炼出版索引；完整可复制提示词见网页模板库和项目 <b>content/prompts.json</b>。</div></section>
<section class="prompt-pages">{''.join(ppages)}</section>
<section class="references"><div class="section-kicker">APPENDIX 02 / SOURCES & LIMITS</div><h2>来源、核验与版权声明</h2><p>下列原始来源用于确认豆包工作产品能力、账号身份和安全边界；不是复制官方手册。以上实际操作步骤和案例均为本项目原创，演示表格与人物全部虚构。</p><ol>{refs}</ol><h3>使用边界</h3><p>教程不是产品官方说明、专业法律或财务建议。具体权限、支持地区、资费、会员试用、连接器可用性、模型版本与远程运行范围取决于实时客户端、企业管理员与官方页面。对于必须外发、付款、删除、覆盖、授权变更的动作，不应允许 Agent 在无人确认时执行。</p><div class="end-contact"><div class="section-kicker">STAY IN CONTROL</div><h2>把方法留下，把时间还给自己。</h2><p>微信 <b>AIPMAndy</b> · 个人官网 <a href="https://metaver.vip/">metaver.vip</a> · 公司官网 <a href="https://www.a6no1.cn/">www.a6no1.cn</a></p><p>开源项目 <a href="https://github.com/AIPMAndy/doubao-work-handbook">GitHub / doubao-work-handbook</a><br>在线教程 <a href="{BASE}">{BASE}</a></p><small>AI酋长Andy / 星觉科技 · 非官方独立教程 · {DATE}</small></div></section></body></html>'''

def reading_guide():
 return f"""# 豆包工作保姆级实战攻略 / AI酋长Andy

[网页版手册]({BASE})含 {len(CH)} 章、{len(PR)} 个任务模板，可免费阅读。星觉科技独立制作，非豆包、字节跳动或飞书官方教程。练习使用模拟数据。

## 只读练习 · 会议纪要没写负责人，行动表怎么填？

- [看简答与推导](https://aipmandy.github.io/doubao-work-handbook/#worked-example) · [Worked example](https://aipmandy.github.io/doubao-work-handbook/?lang=en#worked-example)
- 模拟输入　会议原话是“Maya 周五前发提纲。还需要有人核对数字。”
- 预期输出　提纲由 Maya 负责，期限是周五。核对数字的负责人和期限均待确认。
- 例外与边界　逐项保留原话，向主持人确认缺项。不要把上一项的期限套给下一项，也不要发送提醒。
- [英文原题](https://aipmandy.github.io/doubao-work-handbook/?lang=en#practice-check)　due = Friday · owner = Unassigned · figures = No deadline
- [延伸阅读 · 入门练习 · 另一份会议记录](https://aipmandy.github.io/doubao-work-handbook/?lang=zh#quick) · [原始资料 · examples/meeting-demo.md](https://aipmandy.github.io/doubao-work-handbook/examples/meeting-demo.md)
- 只读核对以上示例即可，无需登录或上传材料。浏览器可填英文原题，选 Check answer 查看反馈，再用 Start over 重试。缺项先补齐。链接只定位公开内容，没有提交接口。
- Who owns an action if the meeting notes never say? “Maya will send the outline by Friday. We also need someone to check the figures.” Maya owns the outline due Friday. The figures check has no assigned owner or deadline. Keep the source quote and ask the chair to confirm both missing fields. Do not carry over Friday or send reminders.
- Read the sample without signing in. To check it locally in a browser, open the English exercise, complete each field and select Check answer. Use Start over to retry. No account actions or uploads.

## 把会议记录整理成行动表

1. 按[入门练习]({BASE}#quick)打开[模拟例会记录]({BASE}examples/meeting-demo.md)，区分已经决定的任务和仍需确认的事项。
2. 在[模板库]({BASE}#prompts)搜索“会议”，复制会议纪要转行动表模板。也可以用[任务委托书生成器]({BASE}#builder)填写目标、受众、材料、交付物和限制，检查预览后自行复制到豆包工作。
3. 要求输出 Markdown 表格，每行列出任务、负责人、截止时间和原文依据。对照[验收清单]({BASE}templates/acceptance-checklist.csv)检查结果。小林的竞品对比表须在周五 18:00 前提交，小吴核对权限的完成日期应标为“待确认”。
4. 换用自己的材料前，先阅读[权限与信息治理]({BASE}#ch20)，只提供获准使用的脱敏内容。生成草稿后由人复核，未经确认不对外发送。

## 复用与核验

- [任务委托协议]({BASE}templates/agent-task-protocol.md)可保存为 Markdown，下次按实际任务改写。
- [净省时计算器]({BASE}#calculator)从手工耗时中扣除设置、等待、审核和返工耗时，结果可能为负。输入 5 项整分钟数和每月次数，均为非负整数。空值或不合法输入不显示计算结果。演示为每次 50 − 5 − 8 − 12 − 4 = 21 分钟，每月 8 次合计 2.8 小时。
- [完整章节]({BASE}#chapters)与[中文 PDF]({BASE}downloads/doubao-work-handbook.pdf)提供完整教程。
- [资料来源与适用边界]({BASE}#trust)列出原始依据。资料核验日期为 {DATE}，当前功能和资费以[豆包工作官网](https://www.doubao.com/work)为准。

## English

[Open the handbook]({BASE}) and choose English for guided exercises. The full chapters, templates and PDF are in Chinese. This independent tutorial uses simulated examples.

[AI酋长Andy](https://metaver.vip/) · [星觉科技](https://www.a6no1.cn/) · [GitHub 源码](https://github.com/AIPMAndy/doubao-work-handbook)
"""

def main():
 html_content=ui_site().replace('</body>', '<script data-aw="pv-v1">\n(() => {\n if (location.origin!==\'https://aipmandy.github.io\' || top!==self || window.__awVisible || navigator.doNotTrack===\'1\' || navigator.globalPrivacyControl || navigator.webdriver) return;\n const path=\'/doubao-work-handbook/\';\n if (path===\'/\' ? ![\'/\',\'/index.html\'].includes(location.pathname) : !location.pathname.startsWith(path)) return;\n window.__awVisible=true;\n let sent=false;\n function show(){\n  if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n  requestAnimationFrame(()=>requestAnimationFrame(()=>{\n   if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n   sent=true;\n   document.removeEventListener(\'visibilitychange\',show);\n   fetch(\'https://metaver.vip/api/analytics/collect\',{method:\'POST\',credentials:\'omit\',referrerPolicy:\'no-referrer\',keepalive:true,body:JSON.stringify({type:\'PAGE_VIEW\',path,target:\'pages:visible-v1\'})}).catch(()=>{});\n  }));\n }\n document.addEventListener(\'visibilitychange\',show);\n show();\n})();\n</script>\n</body>')
 (ROOT/'index.html').write_text(html_content,encoding='utf-8')
 (ROOT/'llms.txt').write_text(reading_guide(),encoding='utf-8')
 (ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n',encoding='utf-8')
 (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+BASE+'</loc></url></urlset>\n',encoding='utf-8')
 # Produce PDF from exactly the same JSON. The print HTML is kept as an editable build source.
 pdf_html=print_html()
 (ROOT/'downloads').mkdir(exist_ok=True)
 (ROOT/'downloads/doubao-work-handbook-source.html').write_text(pdf_html,encoding='utf-8')
 HTML(string=pdf_html,base_url=ROOT.as_uri()+'/').write_pdf(str(ROOT/'downloads/doubao-work-handbook.pdf'))
 # Github Pages in repository root serves the project directory itself; `docs/` is an independent-repo ready duplicate.
 dst=ROOT/'docs'
 for name in ['index.html','robots.txt','sitemap.xml','llms.txt']:
  shutil.copy2(ROOT/name,dst/name)
 for directory in ['assets','examples','templates']:
  shutil.copytree(ROOT/directory,dst/directory,dirs_exist_ok=True)
 (dst/'downloads').mkdir(exist_ok=True)
 shutil.copy2(ROOT/'downloads/doubao-work-handbook.pdf',dst/'downloads/doubao-work-handbook.pdf')
 print(f'generated site ({len(html_content):,} chars); PDF {(ROOT/"downloads/doubao-work-handbook.pdf").stat().st_size:,} bytes; {len(CH)} chapters; {len(PR)} prompts')
if __name__=='__main__':main()
