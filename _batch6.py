with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Chapter summary auto-generation
summary_js = '''
// 自动生成章节摘要
var _summaryPending=false;
async function autoGenChapterSummary(ch,content){
  if(_summaryPending||!content||content.length<500)return;
  _summaryPending=true;
  try{
    var res=await api('POST','/api/ai',{messages:[{role:'system',content:'\\u5c06\\u7ae0\\u8282\\u5185\\u5bb9\\u6982\\u62ec\\u621080\\u5b57\\u4ee5\\u5185\\u6458\\u8981\\uff0c\\u63d0\\u70bc\\u5173\\u952e\\u60c5\\u8282/\\u51b2\\u7a81/\\u8f6c\\u6298\\u3002\\u53ea\\u8f93\\u51fa\\u6458\\u8981\\u672c\\u8eab\\u3002'},{role:'user',content:content.slice(0,2000)}],max_tokens:150});
    if(res.content&&res.content.length>5){
      ch.summary=res.content.slice(0,200);
      await api('PUT','/api/works/'+S.currentWorkId+'/chapters/'+ch.id,{summary:ch.summary});
    }
  }catch(e){}
  _summaryPending=false;
}
function getRecentSummaries(n){
  n=n||8;
  var w=S.works.find(function(x){return x.id===S.currentWorkId;});
  if(!w||!w.chapters)return '';
  var chs=w.chapters.filter(function(c){return c.summary&&c.content;});
  if(!chs.length)return '';
  var recent=chs.slice(-n);
  return '\\n\\n【\\u6700\\u8fd1\\u7ae0\\u8282\\u6458\\u8981(\\u7528\\u4e8e\\u4fdd\\u6301\\u8fde\\u8d2f）：】\\n'+recent.map(function(c,i){return '\\u7b2c'+(w.chapters.indexOf(c)+1)+'\\u7ae0 '+c.title+'\\uff1a'+(c.summary||'');}).join('\\n');
}
function getNearbyForeshadows(){
  var w=S.works.find(function(x){return x.id===S.currentWorkId;});if(!w)return '';
  var list=(w.foreshadows||[]).filter(function(f){return f.status==='\\u672a\\u6536';});
  if(!list.length)return '';
  return '\\n\\n【\\u5f85\\u6536\\u4f0f\\u7b14(\\u5efa\\u8bae\\u5728\\u672c\\u7ae0\\u6536\\u7ebf）：】\\n'+list.slice(0,5).map(function(f,i){return (i+1)+'. '+f.content;}).join('\\n');
}
'''

# Insert after var _charUpdatePending
c = c.replace("var _charUpdatePending=false;", summary_js + "\nvar _charUpdatePending=false;")

# 2. Wire autoGenChapterSummary into saveChapter
old_save = "if(content&&content.length>200)autoUpdateCharStates(content);"
new_save = "if(content&&content.length>200)autoUpdateCharStates(content);\n  if(content&&content.length>500&&ch.contentOld!==content)autoGenChapterSummary(ch,content);\n  ch.contentOld=content;"
c = c.replace(old_save, new_save)

# 3. Inject summaries and foreshadow into AI writing prompt
# Find where the AI user prompt is built
old_prompt = "var sys='你是专业中文网文作家。根据上文续写，字数在'+_wWordTarget+'到'+_wWordMax+'字之间。节奏明快、多用对话动作描写、结尾留钩子。'+(_wpmMap[_wpm]||'');"
# We need to add summaries and foreshadow after this but before the direction/extra
# Find the user variable building
old_user = "var user='【已写内容：】\\n'+(content||'').slice(-2000);"
new_user = "var user='【已写内容：】\\n'+(content||'').slice(-2000);\n  var sm=getRecentSummaries(8);if(sm)user+=sm;\n  var fh=getNearbyForeshadows();if(fh)user+=fh;"
c = c.replace(old_user, new_user)

# 4. Smart assistant FAB
assistant_html = '''
<div id="assistantFAB" onclick="toggleAssistantPanel()" style="position:fixed;bottom:24px;right:24px;width:44px;height:44px;border-radius:50%;background:linear-gradient(135deg,var(--pri),#7C3AED);color:white;display:flex;align-items:center;justify-content:center;font-size:18px;cursor:pointer;z-index:8000;box-shadow:0 4px 20px rgba(41,118,255,0.4);transition:all .2s;user-select:none" title="\\u667a\\u80fd\\u52a9\\u624b">\\ud83e\\udd16</div>
<div id="assistantPanel" style="display:none;position:fixed;bottom:80px;right:24px;width:320px;max-height:420px;background:var(--bg2);border:1px solid var(--border);border-radius:12px;box-shadow:0 8px 32px rgba(0,0,0,0.12);z-index:8000;overflow:hidden;flex-direction:column">
  <div style="display:flex;align-items:center;justify-content:space-between;padding:10px 14px;border-bottom:1px solid var(--border);background:var(--pri3)">
    <span style="font-weight:600;font-size:13px;color:var(--pri)">\\ud83e\\udd16 \\u667a\\u80fd\\u52a9\\u624b</span>
    <button onclick="closeAssistantPanel()" style="background:none;border:none;font-size:16px;cursor:pointer;color:var(--text3)">\\u00d7</button>
  </div>
  <div id="assistantBody" style="flex:1;overflow-y:auto;padding:10px 12px;font-size:12px;line-height:1.7">
    <div style="color:var(--text3);text-align:center;padding:20px 0">\\u70b9\\u51fb \\u201c\\ud83d\\udd0d \\u626b\\u63cf\\u201d \\u68c0\\u67e5\\u5f53\\u524d\\u72b6\\u6001</div>
  </div>
  <div style="display:flex;gap:6px;padding:8px 12px;border-top:1px solid var(--border);background:var(--bg3)">
    <button class="btn btn-primary btn-sm" style="flex:1" onclick="runAssistantScan()">\\ud83d\\udd0d \\u626b\\u63cf</button>
    <button class="btn btn-sm" onclick="closeAssistantPanel()">\\u5173\\u95ed</button>
  </div>
</div>
'''

# Insert before </body>
c = c.replace('</body>', assistant_html + '\n</body>')

# 5. Assistant JS functions
assistant_js = '''
// \\u667a\\u80fd\\u52a9\\u624b
function toggleAssistantPanel(){
  var p=document.getElementById('assistantPanel');
  var show=p.style.display!=='flex';
  p.style.display=show?'flex':'none';
  if(show)runAssistantScan();
}
function closeAssistantPanel(){document.getElementById('assistantPanel').style.display='none';}
function assistantAddItem(icon,msg,action,label){
  var b=document.getElementById('assistantBody');if(!b)return;
  var empty=b.querySelector('.empty-hint');if(empty)empty.remove();
  var el=document.createElement('div');
  el.style.cssText='padding:6px 8px;background:var(--bg3);border-radius:var(--r);margin-bottom:4px;display:flex;align-items:flex-start;gap:6px;font-size:11px;line-height:1.6';
  el.innerHTML='<span>'+icon+'</span><div style="flex:1;color:var(--text2)">'+msg+'</div>'+(action?'<button class="btn btn-xs btn-primary" onclick="'+action+'">'+(label||'\\u6267\\u884c')+'</button>':'');
  b.appendChild(el);
}
function runAssistantScan(){
  var b=document.getElementById('assistantBody');if(!b)return;
  b.innerHTML='<div style="text-align:center;padding:10px"><span class="spinner"></span> \\u626b\\u63cf\\u4e2d...</div>';
  setTimeout(function(){
    b.innerHTML='';
    var w=S.works.find(function(x){return x.id===S.currentWorkId;});
    var c=w?w.chapters.find(function(x){return x.id===S.currentChapterId;}):null;
    var ta=document.getElementById('edArea');var text=ta?ta.value:'';
    if(w&&c){
      var len=text.length;
      if(len<2100)assistantAddItem('\\ud83d\\udcdd','\\u672c\\u7ae0\\u4ec5'+len+'\\u5b57\\uff0c\\u76ee\\u68072100-2600\\u5b57','setRP(\\'write\\')','\\u53bb\\u5199\\u4f5c');
      else if(len<=2600)assistantAddItem('\\u2705','\\u5b57\\u6570\\u8fbe\\u6807('+len+'\\u5b57）');
      else assistantAddItem('\\u26a0\\ufe0f','\\u8d85\\u8fc7\\u4e0a\\u9650('+len+'\\u5b57）','runTrimAuto()','\\u88c1\\u526a');
    }
    if(!b.children.length)assistantAddItem('\\u2705','\\u4e00\\u5207\\u6b63\\u5e38\\uff0c\\u7ee7\\u7eed\\u5199\\u4f5c\\u5427\\uff01');
  },300);
}
'''

# Insert the assistant JS before init function
c = c.replace("function init(){", assistant_js + "\nfunction init(){")

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Batch 6 done')
