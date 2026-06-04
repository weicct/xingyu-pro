const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 3000;
const DATA_DIR = path.join(__dirname, 'data');

app.use(express.json({ limit: '10mb' }));
// HTML文件不缓存，避免开发时改了 index.html 浏览器还是旧版本
app.use(function(req,res,next){if(req.path.endsWith('.html'))res.setHeader('Cache-Control','no-cache, must-revalidate');next();});
app.use(express.static(path.join(__dirname, 'public')));

if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR);

function readData(file, def) {
  const fp = path.join(DATA_DIR, file);
  if (!fs.existsSync(fp)) { fs.writeFileSync(fp, JSON.stringify(def, null, 2), 'utf8'); return def; }
  try { return JSON.parse(fs.readFileSync(fp, 'utf8')); } catch(e) { return def; }
}
function writeData(file, data) {
  fs.writeFileSync(path.join(DATA_DIR, file), JSON.stringify(data, null, 2), 'utf8');
}

// 设置
app.get('/api/settings', (req, res) => res.json(readData('settings.json', { apiKey:'', platform:'fanqie' })));
app.post('/api/settings', (req, res) => { writeData('settings.json', req.body); res.json({ ok:true }); });

// 作品
app.get('/api/works', (req, res) => res.json(readData('works.json', [])));
app.post('/api/works', (req, res) => {
  const works = readData('works.json', []);
  const work = {
    id: Date.now()+'',
    ...req.body,
    chapters: [],
    outline: '',
    detailOutlines: {},
    styleId: '',
    outlineLocked: false,
    // v6新增：雪花法字段
    snowflake: { step: 0, oneLine: '', onePara: '', world: '', chars: '', rough: '', locked: false },
    // v6新增：孵化状态
    incubateStatus: 'none', // none / incubating / done
    incubateProgress: '',
    incubateLog: [],
    createdAt: new Date().toISOString()
  };
  works.push(work); writeData('works.json', works); res.json(work);
});
app.put('/api/works/:id', (req, res) => {
  const works = readData('works.json', []);
  const i = works.findIndex(w => w.id === req.params.id);
  if (i === -1) return res.status(404).json({ error:'not found' });
  works[i] = { ...works[i], ...req.body };
  writeData('works.json', works); res.json(works[i]);
});
app.delete('/api/works/:id', (req, res) => {
  let works = readData('works.json', []);
  works = works.filter(w => w.id !== req.params.id);
  writeData('works.json', works); res.json({ ok:true });
});

const FANQI_STATS_FILE = path.join(__dirname, 'data', 'fanqi-stats.json');

// 接收油猴脚本推送的数据
app.post('/api/fanqi-stats', (req, res) => {
  try {
    let existing = [];
    if (fs.existsSync(FANQI_STATS_FILE)) {
      existing = JSON.parse(fs.readFileSync(FANQI_STATS_FILE, 'utf8'));
    }
    const newEntry = { ...req.body, syncTime: new Date().toISOString() };
    existing.push(newEntry);
    // 只保留最近90条记录
    if (existing.length > 90) existing = existing.slice(-90);
    fs.writeFileSync(FANQI_STATS_FILE, JSON.stringify(existing, null, 2));
    res.json({ ok: true });
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

// 前端读取历史数据
app.get('/api/fanqi-stats', (req, res) => {
  try {
    if (!fs.existsSync(FANQI_STATS_FILE)) return res.json([]);
    const data = JSON.parse(fs.readFileSync(FANQI_STATS_FILE, 'utf8'));
    res.json(data);
  } catch (e) {
    res.json([]);
  }
});

// 提供油猴脚本下载
app.get('/fanqi-stats.user.js', (req, res) => {
  const scriptPath = path.join(__dirname, 'public', 'fanqi-stats.user.js');
  if (fs.existsSync(scriptPath)) {
    res.setHeader('Content-Type', 'application/javascript');
    res.sendFile(scriptPath);
  } else {
    res.status(404).send('脚本文件不存在');
  }
});


// 章节
app.post('/api/works/:id/chapters', (req, res) => {
  const works = readData('works.json', []);
  const work = works.find(w => w.id === req.params.id);
  if (!work) return res.status(404).json({ error:'not found' });
  const chapter = {
    id: Date.now()+'',
    content: '',   // 默认空内容，允许req.body.content覆盖
    ...req.body,
    history: [],
    notes: '',   // v6新增：章节备注
    locked: false, // v6新增：锁定防误改
    createdAt: new Date().toISOString()
  };
  if (!work.chapters) work.chapters = [];
  work.chapters.push(chapter);
  writeData('works.json', works); res.json(chapter);
});
app.put('/api/works/:id/chapters/:cid', (req, res) => {
  const works = readData('works.json', []);
  const work = works.find(w => w.id === req.params.id);
  if (!work) return res.status(404).json({ error:'not found' });
  const ci = work.chapters.findIndex(c => c.id === req.params.cid);
  if (ci === -1) return res.status(404).json({ error:'not found' });
  // 记录时光机，附带触发原因
  if (req.body.content !== undefined && work.chapters[ci].content !== req.body.content) {
    if (!work.chapters[ci].history) work.chapters[ci].history = [];
    work.chapters[ci].history.unshift({
      content: work.chapters[ci].content,
      savedAt: new Date().toISOString(),
      reason: req.body._historyReason || '保存'
    });
    if (work.chapters[ci].history.length > 20) work.chapters[ci].history = work.chapters[ci].history.slice(0, 20);
  }
  // 清掉辅助字段
  const { _historyReason, ...updateBody } = req.body;
  work.chapters[ci] = { ...work.chapters[ci], ...updateBody };
  writeData('works.json', works); res.json(work.chapters[ci]); // 返回完整章节含history
});
app.delete('/api/works/:id/chapters/:cid', (req, res) => {
  const works = readData('works.json', []);
  const work = works.find(w => w.id === req.params.id);
  if (!work) return res.status(404).json({ error:'not found' });
  work.chapters = work.chapters.filter(c => c.id !== req.params.cid);
  writeData('works.json', works); res.json({ ok:true });
});

// 章节重排序（v6新增）

// ===== 伏笔接口（完整版）  =====

// 获取当前作品所有伏笔
app.get('/api/works/:workId/foreshadows', (req, res) => {
  const works = readData('works.json', []);
  const w = works.find(x => x.id === req.params.workId);
  if (!w) return res.status(404).json({ error: 'not found' });
  res.json(w.foreshadows || []);
});

// 提取伏笔（带全局去重）
app.post('/api/works/:workId/foreshadows/extract', (req, res) => {
  const { text, chapterNum } = req.body;
  const workId = req.params.workId;
  const works = readData('works.json', []);
  const w = works.find(x => x.id === workId);
  if (!w) return res.status(404).json({ error: '作品不存在' });
  if (!w.foreshadows) w.foreshadows = [];
  const newFores = [];
  const seenContents = new Set(w.foreshadows.map(f => f.content));
  // 1. 旧格式 **预埋伏笔**:
  const oldForeshadowRegex = /\*\*预埋伏笔\*\*\s*[:：]\s*([\s\S]+?)(?=\n\n|$)/g;
  let oldMatch;
  while ((oldMatch = oldForeshadowRegex.exec(text)) !== null) {
    const content = oldMatch[1].trim();
    const items = content.split(/\d+\.\s*/).filter(item => item.trim().length > 0);
    items.forEach(item => {
      let cleanItem = item.trim().replace(/[；。，、！？]$/, '');
      if (cleanItem.length < 6 || cleanItem.length > 50 || seenContents.has(cleanItem)) return;
      seenContents.add(cleanItem);
      newFores.push({ id: Date.now()+'_'+Math.random().toString(36).slice(2,6), content: cleanItem, type: '伏笔', fromChapter: chapterNum || '未知', planCollectChapter: '', status: '待回收', importance: '中' });
    });
  }
  // 2. 新格式【伏笔】【钩子】【爽点】
  const ptn = /【伏笔】([^】]+?)(?:\s*\|\s*(\d+章))?/g;
  let m;
  while ((m = ptn.exec(text)) !== null) {
    const content = m[1].trim();
    if (content.length < 6 || content.length > 50 || seenContents.has(content)) continue;
    seenContents.add(content);
    newFores.push({ id: Date.now()+'_'+Math.random().toString(36).slice(2,6), content, type: '伏笔', fromChapter: chapterNum||'?', planCollectChapter: m[2]||'', status: '待回收', importance: '中' });
  }
  const hookPtn = /【钩子】([^】]+?)/g;
  while ((m = hookPtn.exec(text)) !== null) {
    const content = m[1].trim();
    if (content.length < 6 || content.length > 50 || seenContents.has(content)) continue;
    seenContents.add(content);
    newFores.push({ id: Date.now()+'_'+Math.random().toString(36).slice(2,6), content, type: '钩子', fromChapter: chapterNum||'?', planCollectChapter: '', status: '待回收', importance: '中' });
  }
  const spPtn = /【爽点】([^】]+?)/g;
  while ((m = spPtn.exec(text)) !== null) {
    const content = m[1].trim();
    if (content.length < 6 || content.length > 50 || seenContents.has(content)) continue;
    seenContents.add(content);
    newFores.push({ id: Date.now()+'_'+Math.random().toString(36).slice(2,6), content, type: '爽点', fromChapter: chapterNum||'?', planCollectChapter: '', status: '待回收', importance: '中' });
  }
  // 3. AI常用文本格式
  const hookRegex = /本章钩子\s*[:：]\s*([\s\S]+?)(?=\n\n|$)/g;
  let hookMatch;
  while ((hookMatch = hookRegex.exec(text)) !== null) {
    const content = hookMatch[1].trim();
    if (content.length < 6 || content.length > 50 || seenContents.has(content)) continue;
    seenContents.add(content);
    newFores.push({ id: Date.now()+'_'+Math.random().toString(36).slice(2,6), content, type: '钩子', fromChapter: chapterNum||'?', planCollectChapter: '', status: '待回收', importance: '中' });
  }
  const shuangdianRegex = /本章爽点\s*[:：]\s*([\s\S]+?)(?=\n\n|$)/g;
  let sdMatch;
  while ((sdMatch = shuangdianRegex.exec(text)) !== null) {
    const content = sdMatch[1].trim();
    if (content.length < 6 || content.length > 50 || seenContents.has(content)) continue;
    seenContents.add(content);
    newFores.push({ id: Date.now()+'_'+Math.random().toString(36).slice(2,6), content, type: '爽点', fromChapter: chapterNum||'?', planCollectChapter: '', status: '待回收', importance: '中' });
  }
  w.foreshadows.push(...newFores);
  writeData('works.json', works);
  res.json(newFores);
});

// 标记已回收
app.put('/api/foreshadows/:id/done', (req, res) => {
  const works = readData('works.json', []);
  for (const w of works) {
    if (!w.foreshadows) continue;
    const f = w.foreshadows.find(x => x.id === req.params.id);
    if (f) { f.status = '已回收'; writeData('works.json', works); return res.json({ success: true }); }
  }
  res.status(404).json({ error: 'not found' });
});

// 修改伏笔
app.put('/api/foreshadows/:id', (req, res) => {
  const works = readData('works.json', []);
  for (const w of works) {
    if (!w.foreshadows) continue;
    const f = w.foreshadows.find(x => x.id === req.params.id);
    if (f) { Object.assign(f, req.body); writeData('works.json', works); return res.json({ success: true }); }
  }
  res.status(404).json({ error: 'not found' });
});

// 删除单条伏笔
app.delete('/api/foreshadows/:id', (req, res) => {
  const works = readData('works.json', []);
  for (const w of works) {
    if (!w.foreshadows) continue;
    const index = w.foreshadows.findIndex(x => x.id === req.params.id);
    if (index !== -1) { w.foreshadows.splice(index, 1); writeData('works.json', works); return res.json({ success: true }); }
  }
  res.status(404).json({ error: 'not found' });
});

// 清空当前作品所有伏笔
app.delete('/api/works/:workId/foreshadows', (req, res) => {
  const works = readData('works.json', []);
  const w = works.find(x => x.id === req.params.workId);
  if (!w) return res.status(404).json({ error: 'not found' });
  w.foreshadows = [];
  writeData('works.json', works);
  res.json({ success: true });
});

// 手动添加伏笔
app.post('/api/works/:workId/foreshadows', (req, res) => {
  const works = readData('works.json', []);
  const w = works.find(x => x.id === req.params.workId);
  if (!w) return res.status(404).json({ error: 'not found' });
  if (!w.foreshadows) w.foreshadows = [];
  const newForeshadow = { id: Date.now() + '_' + Math.random().toString(36).slice(2, 6), ...req.body, status: '待回收' };
  w.foreshadows.push(newForeshadow);
  writeData('works.json', works);
  res.json(newForeshadow);
});
app.put('/api/works/:id/chapters-order', (req, res) => {
  const works = readData('works.json', []);
  const work = works.find(w => w.id === req.params.id);
  if (!work) return res.status(404).json({ error:'not found' });
  const { order } = req.body; // array of chapter ids
  if (!Array.isArray(order)) return res.status(400).json({ error:'order must be array' });
  const map = {};
  work.chapters.forEach(c => map[c.id] = c);
  work.chapters = order.map(id => map[id]).filter(Boolean);
  writeData('works.json', works); res.json({ ok:true });
});

// 角色库
app.get('/api/chars', (req, res) => res.json(readData('chars.json', [])));
app.post('/api/chars', (req, res) => {
  const chars = readData('chars.json', []);
  const char = { id: Date.now()+'', ...req.body, createdAt: new Date().toISOString() };
  chars.push(char); writeData('chars.json', chars); res.json(char);
});
app.put('/api/chars/:id', (req, res) => {
  const chars = readData('chars.json', []);
  const i = chars.findIndex(c => c.id === req.params.id);
  if (i === -1) return res.status(404).json({ error:'not found' });
  chars[i] = { ...chars[i], ...req.body };
  writeData('chars.json', chars); res.json(chars[i]);
});
app.delete('/api/chars/:id', (req, res) => {
  let chars = readData('chars.json', []);
  chars = chars.filter(c => c.id !== req.params.id);
  writeData('chars.json', chars); res.json({ ok:true });
});

// 词条库
app.get('/api/vocab', (req, res) => res.json(readData('vocab.json', [])));
app.post('/api/vocab', (req, res) => {
  const vocab = readData('vocab.json', []);
  const item = { id: Date.now()+'', ...req.body, createdAt: new Date().toISOString() };
  vocab.push(item); writeData('vocab.json', vocab); res.json(item);
});
app.put('/api/vocab/:id', (req, res) => {
  const vocab = readData('vocab.json', []);
  const i = vocab.findIndex(v => v.id === req.params.id);
  if (i === -1) return res.status(404).json({ error:'not found' });
  vocab[i] = { ...vocab[i], ...req.body };
  writeData('vocab.json', vocab); res.json(vocab[i]);
});
app.delete('/api/vocab/:id', (req, res) => {
  let vocab = readData('vocab.json', []);
  vocab = vocab.filter(v => v.id !== req.params.id);
  writeData('vocab.json', vocab); res.json({ ok:true });
});

// 世界观
app.get('/api/world', (req, res) => res.json(readData('world.json', {})));
app.post('/api/world', (req, res) => { writeData('world.json', req.body); res.json({ ok:true }); });

// 风格库
app.get('/api/styles', (req, res) => res.json(readData('styles.json', [])));
app.post('/api/styles', (req, res) => {
  const styles = readData('styles.json', []);
  const style = { id: Date.now()+'', ...req.body, createdAt: new Date().toISOString() };
  styles.push(style); writeData('styles.json', styles); res.json(style);
});
app.put('/api/styles/:id', (req, res) => {
  const styles = readData('styles.json', []);
  const i = styles.findIndex(s => s.id === req.params.id);
  if (i === -1) return res.status(404).json({ error:'not found' });
  styles[i] = { ...styles[i], ...req.body };
  writeData('styles.json', styles); res.json(styles[i]);
});
app.delete('/api/styles/:id', (req, res) => {
  let styles = readData('styles.json', []);
  styles = styles.filter(s => s.id !== req.params.id);
  writeData('styles.json', styles); res.json({ ok:true });
});

// 规则库
app.get('/api/rules', (req, res) => res.json(readData('rules.json', [])));
app.post('/api/rules', (req, res) => {
  const rules = readData('rules.json', []);
  const rule = { id: Date.now()+'', ...req.body, enabled: true, createdAt: new Date().toISOString() };
  rules.push(rule); writeData('rules.json', rules); res.json(rule);
});
app.put('/api/rules/:id', (req, res) => {
  const rules = readData('rules.json', []);
  const i = rules.findIndex(r => r.id === req.params.id);
  if (i === -1) return res.status(404).json({ error:'not found' });
  rules[i] = { ...rules[i], ...req.body };
  writeData('rules.json', rules); res.json(rules[i]);
});
app.delete('/api/rules/:id', (req, res) => {
  let rules = readData('rules.json', []);
  rules = rules.filter(r => r.id !== req.params.id);
  writeData('rules.json', rules); res.json({ ok:true });
});

// AI普通
app.post('/api/ai', async (req, res) => {
  const settings = readData('settings.json', {});
  if (!settings.apiKey) return res.status(400).json({ error:'请先填写 API Key' });
  try {
    const response = await fetch('https://api.deepseek.com/chat/completions', {
      method:'POST',
      headers:{ 'Content-Type':'application/json', 'Authorization':'Bearer '+settings.apiKey },
      body: JSON.stringify({ model:'deepseek-chat', max_tokens: req.body.max_tokens||1500, messages: req.body.messages })
    });
    const data = await response.json();
    if (data.error) return res.status(400).json({ error: data.error.message });
    res.json({ content: data.choices[0].message.content });
  } catch(e) { res.status(500).json({ error: e.message }); }
});

// AI流式
app.post('/api/ai/stream', async (req, res) => {
  const settings = readData('settings.json', {});
  if (!settings.apiKey) { res.status(400).json({ error:'请先填写 API Key' }); return; }
  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');
  res.setHeader('Access-Control-Allow-Origin', '*');
  try {
    const response = await fetch('https://api.deepseek.com/chat/completions', {
      method:'POST',
      headers:{ 'Content-Type':'application/json', 'Authorization':'Bearer '+settings.apiKey },
      body: JSON.stringify({ model:'deepseek-chat', max_tokens: req.body.max_tokens||2000, messages: req.body.messages, stream: true })
    });
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value);
      for (const line of chunk.split('\n')) {
        if (!line.startsWith('data: ')) continue;
        const data = line.slice(6);
        if (data === '[DONE]') { res.write('data: [DONE]\n\n'); continue; }
        try {
          const parsed = JSON.parse(data);
          const delta = parsed.choices?.[0]?.delta?.content;
          if (delta) res.write(`data: ${JSON.stringify({ text: delta })}\n\n`);
        } catch(e) {}
      }
    }
    res.end();
  } catch(e) {
    res.write(`data: ${JSON.stringify({ error: e.message })}\n\n`);
    res.end();
  }
});

// 获取局域网IP
function getLocalIP(){
  var os=require('os');
  var ifaces=os.networkInterfaces();
  for(var name in ifaces){
    for(var i=0;i<ifaces[name].length;i++){
      var iface=ifaces[name][i];
      if(iface.family==='IPv4'&&!iface.internal)return iface.address;
    }
  }
  return 'localhost';
}

app.listen(PORT, '0.0.0.0', () => {
  console.log('\n  ✦ 星月写作Pro v7 已启动！');
  console.log('  ✦ 本机访问：http://localhost:' + PORT);
  console.log('  ✦ 局域网访问：http://'+getLocalIP()+':' + PORT);
  console.log('  ✦ 按 Ctrl+C 停止\n');
});
