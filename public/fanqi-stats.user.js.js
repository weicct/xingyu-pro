// ==UserScript==
// @name         番茄后台数据同步到星月写作
// @namespace    xingyu-fanqi-sync
// @version      1.0
// @description  自动抓取番茄小说后台数据，同步到本地星月写作
// @author       星月写作
// @match        https://fanqienovel.com/main/writer/*
// @grant        GM_xmlhttpRequest
// @grant        GM_setValue
// @grant        GM_getValue
// @connect      127.0.0.1
// ==/UserScript==

(function() {
  'use strict';

  const XINGYU_API = 'http://127.0.0.1:3000/api/fanqi-stats';
  const SYNC_INTERVAL = 30000; // 30秒自动同步一次

  // ── 抓取页面数据 ──────────────────────────────────────
  function extractStats() {
    const stats = {
      syncTime: new Date().toISOString(),
      url: location.href,
      data: {}
    };

    // 抓取所有数字卡片
    // 番茄后台数据卡片通用结构：标题在上，数字在下
    const cards = document.querySelectorAll('[class*="data-item"], [class*="stat-item"], [class*="number-card"]');

    cards.forEach(card => {
      const label = card.querySelector('[class*="title"], [class*="label"], [class*="name"]');
      const value = card.querySelector('[class*="value"], [class*="number"], [class*="count"]');
      if (label && value) {
        const key = label.textContent.trim().replace(/[①②③④⑤]/g, '').trim();
        const val = value.textContent.trim().replace(/,/g, '');
        if (key && val) stats.data[key] = isNaN(val) ? val : Number(val);
      }
    });

    // 备用方案：直接找页面上的数字标签
    // 小说数据页
    tryExtract(stats, '阅读人数');
    tryExtract(stats, '在读人数');
    tryExtract(stats, '加书架人数');
    tryExtract(stats, '催更人数');
    tryExtract(stats, '追更人数');
    tryExtract(stats, '作品评分');
    tryExtract(stats, '评论次数');
    // 整体数据页
    tryExtract(stats, '总展现量');
    tryExtract(stats, '总阅读量');
    tryExtract(stats, '点击率');
    tryExtract(stats, '点赞数');
    tryExtract(stats, '总加入书架量');

    // 抓取图表趋势数据（如果能拿到）
    tryExtractChart(stats);

    return stats;
  }

  function tryExtract(stats, keyword) {
    // 在整个页面里找包含关键词的元素，然后找其兄弟元素里的数字
    const allEls = document.querySelectorAll('*');
    for (let el of allEls) {
      if (el.children.length === 0 && el.textContent.trim() === keyword) {
        // 找父元素里的数字
        const parent = el.closest('[class*="item"], [class*="card"], [class*="stat"]') || el.parentElement;
        if (parent) {
          const nums = parent.querySelectorAll('*');
          for (let n of nums) {
            if (n.children.length === 0 && n !== el) {
              const txt = n.textContent.trim().replace(/,/g, '');
              if (/^[\d,.%]+$/.test(txt)) {
                stats.data[keyword] = isNaN(txt) ? txt : Number(txt);
                break;
              }
            }
          }
        }
        break;
      }
    }
  }

  function tryExtractChart(stats) {
    // 尝试从echarts实例或window变量里拿图表数据
    try {
      // 番茄可能把数据存在window.__INITIAL_STATE__或类似变量里
      const keys = ['__INITIAL_STATE__', '__NUXT__', '__pageData__', 'statsData'];
      for (let k of keys) {
        if (window[k]) {
          stats.chartData = JSON.stringify(window[k]).slice(0, 2000);
          break;
        }
      }
    } catch(e) {}
  }

  // ── 发送到星月写作 ──────────────────────────────────────
  function syncToXingyu(stats) {
    GM_xmlhttpRequest({
      method: 'POST',
      url: XINGYU_API,
      headers: { 'Content-Type': 'application/json' },
      data: JSON.stringify(stats),
      onload: function(res) {
        if (res.status === 200) {
          updateSyncBtn('✅ 已同步', '#22c55e');
          setTimeout(() => updateSyncBtn('🔄 同步到星月写作', '#4361ee'), 2000);
        } else {
          updateSyncBtn('❌ 同步失败', '#ef4444');
        }
      },
      onerror: function() {
        updateSyncBtn('❌ 星月写作未启动', '#ef4444');
        setTimeout(() => updateSyncBtn('🔄 同步到星月写作', '#4361ee'), 3000);
      }
    });
  }

  // ── UI：在番茄后台右上角加同步按钮 ──────────────────────────────────────
  function addSyncBtn() {
    const btn = document.createElement('button');
    btn.id = 'xingyu-sync-btn';
    btn.textContent = '🔄 同步到星月写作';
    btn.style.cssText = `
      position: fixed;
      top: 14px;
      right: 20px;
      z-index: 9999;
      background: #4361ee;
      color: white;
      border: none;
      border-radius: 20px;
      padding: 8px 18px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      box-shadow: 0 2px 12px rgba(67,97,238,0.35);
      transition: all .2s;
      font-family: 'Microsoft YaHei', sans-serif;
    `;
    btn.onclick = () => {
      updateSyncBtn('⏳ 抓取中...', '#f59e0b');
      const stats = extractStats();
      syncToXingyu(stats);
    };
    btn.onmouseover = () => btn.style.transform = 'translateY(-1px)';
    btn.onmouseout = () => btn.style.transform = '';
    document.body.appendChild(btn);
  }

  function updateSyncBtn(text, color) {
    const btn = document.getElementById('xingyu-sync-btn');
    if (btn) { btn.textContent = text; btn.style.background = color; }
  }

  // ── 自动同步：页面加载后延迟3秒抓一次 ──────────────────────────────────────
  function autoSync() {
    const stats = extractStats();
    if (Object.keys(stats.data).length > 0) {
      syncToXingyu(stats);
    }
  }

  // ── 初始化 ──────────────────────────────────────
  window.addEventListener('load', () => {
    setTimeout(() => {
      addSyncBtn();
      autoSync();
    }, 3000); // 等页面数据渲染完
  });

  // 路由变化时重新抓（番茄是SPA）
  let lastUrl = location.href;
  new MutationObserver(() => {
    if (location.href !== lastUrl) {
      lastUrl = location.href;
      setTimeout(autoSync, 3000);
    }
  }).observe(document, { subtree: true, childList: true });

})();
