with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. 审核委员会 (add button to review panel + function)
committee_js = '''
// 审核委员会
async function runCommitteeReview(){
  if(!opCheck('\\u5ba1\\u6838\\u59d4\\u5458\\u4f1a'))return;
  try{
    var ta=document.getElementById('edArea');var content=ta?ta.value:'';
    if(!content.trim()){toast('\\u7ae0\\u8282\\u5185\\u5bb9\\u4e3a\\u7a7a','warn');return;}
    var st=document.getElementById('reviewStatus');var re=document.getElementById('reviewResult');
    showResultPanel('\\ud83c\\udfad \\u5ba1\\u6838\\u59d4\\u5458\\u4f1a');
    st.style.display='flex';st.className='gen-status running';st.innerHTML='<span class="spinner"></span>\\u5ba1\\u7a3f\\u59d4\\u5458\\u4f1a3\\u4f4d\\u89d2\\u8272\\u5e76\\u884c\\u5ba1\\u7a3f...';
    var slice=content.slice(0,2500);
    var roles=[
      {name:'\\ud83d\\udcd6 \\u8bfb\\u8005',prompt:'\\u4f60\\u662f\\u7f51\\u6587\\u8bfb\\u8005\\uff0c\\u7528\\u771f\\u5b9e\\u53e3\\u543b\\u8bc4\\u4ef7\\u3002\\u8f93\\u51faJSON\\uff1a{"score":"X/10","verdict":"\\u603b\\u8bc4","mustFix":["\\u5fc5\\u987b\\u6539\\u7684"],"niceFix":["\\u5efa\\u8bae\\u6539\\u7684"],"optionalFix":["\\u53ef\\u9009\\u6539\\u7684"]}'},
      {name:'\\u2702\\ufe0f \\u7f16\\u8f91',prompt:'\\u4f60\\u662f\\u7f51\\u6587\\u7f16\\u8f91\\uff0c\\u4ece\\u7b7e\\u7ea6\\u89d2\\u5ea6\\u8bc4\\u4ef7\\u3002\\u8f93\\u51faJSON\\uff1a{"score":"X/10","verdict":"\\u603b\\u8bc4","mustFix":["\\u5fc5\\u987b\\u6539\\u7684"],"niceFix":["\\u5efa\\u8bae\\u6539\\u7684"],"optionalFix":["\\u53ef\\u9009\\u6539\\u7684"]}'},
      {name:'\\u270d\\ufe0f \\u767d\\u63cf\\u4e13\\u5bb6',prompt:'\\u4f60\\u662f\\u767d\\u63cf\\u5199\\u4f5c\\u4e13\\u5bb6\\uff0c\\u4e13\\u653b\\u63cf\\u5199\\u6280\\u5de7\\u3002\\u8f93\\u51faJSON\\uff1a{"score":"X/10","verdict":"\\u603b\\u8bc4","mustFix":["\\u5fc5\\u987b\\u6539\\u7684"],"niceFix":["\\u5efa\\u8bae\\u6539\\u7684"],"optionalFix":["\\u53ef\\u9009\\u6539\\u7684"]}'}
    ];
    var results=[];
    for(var r=0;r<roles.length;r++){
      st.innerHTML='<span class="spinner"></span>'+roles[r].name+'\\u5ba1\\u7a3f\\u4e2d...';
      try{
        var res=await api('POST','/api/ai',{messages:[{role:'system',content:roles[r].prompt},{role:'user',content:'\\u7ae0\\u8282\\u5185\\u5bb9\\uff1a\\n'+slice}],max_tokens:800});
        results.push({role:roles[r].name,raw:res.content,data:safeJSONParse(res.content,null)});
      }catch(e){results.push({role:roles[r].name,raw:'\\u5931\\u8d25',data:null});}
    }
    st.innerHTML='<span class="spinner"></span>\\u603b\\u7f16\\u6c47\\u603b\\u4e2d...';
    var allRev=results.map(function(r){return '\\u3010'+r.role+'\\u3011\\n'+(r.data?JSON.stringify(r.data,null,2):r.raw);}).join('\\n\\n');
    var chiefRes=await api('POST','/api/ai',{messages:[{role:'system',content:'\\u4f60\\u662f\\u603b\\u7f16\\uff0c\\u6c47\\u603b\\u5ba1\\u7a3f\\u610f\\u89c1\\uff0c\\u53bb\\u91cd\\u6392\\u5e8f\\u3002\\u8f93\\u51faJSON\\uff1a{"summary":"\\u603b\\u8bc4","mustFix":[{"item":"\\u95ee\\u9898","detail":"\\u539f\\u56e0"}],"niceFix":[{"item":"\\u95ee\\u9898","detail":""}],"optionalFix":[{"item":"\\u4f18\\u5316","detail":""}]}'},{role:'user',content:allRev}],max_tokens:1000});
    var chief=safeJSONParse(chiefRes.content,{summary:'',mustFix:[],niceFix:[],optionalFix:[]});
    var html='<div style="font-size:12px;font-weight:700;margin-bottom:8px">\\ud83c\\udfad \\u5ba1\\u6838\\u59d4\\u5458\\u4f1a\\u62a5\\u544a</div><div style="font-size:11px;padding:8px;background:var(--pri3);border-radius:var(--r);margin-bottom:8px">\\ud83d\\udccc '+(chief.summary||'')+'</div>';
    if(chief.mustFix.length)html+='<div style="font-size:11px;font-weight:600;color:#dc2626;margin-bottom:4px">\\ud83d\\udd34 \\u5fc5\\u987b\\u6539</div>'+chief.mustFix.map(function(f,i){return '<div style="font-size:11px;padding:4px 8px;margin-bottom:2px;background:#fef2f2;border-radius:4px;color:#dc2626">'+(i+1)+'. '+f.item+(f.detail?' \\u2014 '+f.detail:'')+'</div>';}).join('');
    if(chief.niceFix.length)html+='<div style="font-size:11px;font-weight:600;color:#d97706;margin-top:6px">\\ud83d\\udfe0 \\u5efa\\u8bae\\u6539</div>'+chief.niceFix.map(function(f,i){return '<div style="font-size:11px;padding:4px 8px;margin-bottom:2px;background:#fffbeb;border-radius:4px;color:#d97706">'+(i+1)+'. '+f.item+(f.detail?' \\u2014 '+f.detail:'')+'</div>';}).join('');
    if(chief.optionalFix.length)html+='<div style="font-size:11px;font-weight:600;color:var(--text3);margin-top:6px">\\ud83d\\udfe2 \\u53ef\\u9009\\u6539</div>'+chief.optionalFix.map(function(f,i){return '<div style="font-size:11px;padding:4px 8px;margin-bottom:2px;background:var(--bg3);border-radius:4px">'+(i+1)+'. '+f.item+(f.detail?' \\u2014 '+f.detail:'')+'</div>';}).join('');
    re.innerHTML=html;re.style.display='block';
    st.className='gen-status done';st.innerHTML='\\u2705 \\u5ba1\\u6838\\u59d4\\u5458\\u4f1a\\u5b8c\\u6210';
  }catch(e){toast('\\u5ba1\\u6838\\u59d4\\u5458\\u4f1a\\u5931\\u8d25','error');}finally{opRelease();}
}
'''

# Insert after the review-related functions
c = c.replace("function setReviewMode(m,btn){", committee_js + "\nfunction setReviewMode(m,btn){")

# 2. Add committee review button to review panel
c = c.replace(
    "\\u654f\\u611f\\u8bcd</button></div></div>'",
    "\\u654f\\u611f\\u8bcd</button><button class=\"ai-tab\" onclick=\"runCommitteeReview()\" style=\"background:linear-gradient(135deg,var(--pri),#7C3AED);color:white;border:none\">\\ud83c\\udfad \\u5ba1\\u6838\\u59d4\\u5458\\u4f1a</button></div></div>'"
)

# 3. Character state auto-update on save
state_js = '''
// 角色状态自动更新
var _charUpdatePending=false;
async function autoUpdateCharStates(content){
  if(_charUpdatePending)return;
  var workChars=S.chars.filter(function(c){return !c.workId||c.workId===S.currentWorkId;});
  var core=workChars.filter(function(c){return c.importance==='core'||c.role==='\\u4e3b\\u89d2'||c.role==='\\u53cd\\u6d3e';});
  if(!core.length)return;
  _charUpdatePending=true;
  try{
    var desc=core.map(function(c){return c.name+'('+c.role+')\\u5f53\\u524d\\uff1a'+(c.currentState||'\\u65e0');}).join('\\n');
    var res=await api('POST','/api/ai',{messages:[{role:'system',content:'\\u5206\\u6790\\u7ae0\\u8282\\u5185\\u5bb9\\u540e\\u8f93\\u51fa\\u89d2\\u8272\\u72b6\\u6001\\u53d8\\u5316\\u3002\\u4ec5\\u8f93\\u51faJSON\\u6570\\u7ec4\\uff1a[{"name":"\\u89d2\\u8272\\u540d","currentState":"\\u5f53\\u524d\\u72b6\\u6001","status":"active"}]'},{role:'user',content:'\\u7ae0\\u8282\\u5185\\u5bb9(\\u524d1500\\u5b57)\\uff1a\\n'+(content||'').slice(0,1500)+'\\n\\n\\u89d2\\u8272\\uff1a\\n'+desc}],max_tokens:600});
    var updates=safeJSONParse(res.content,[]);
    if(!updates.length){_charUpdatePending=false;return;}
    for(var i=0;i<updates.length;i++){
      var u=updates[i];if(!u.name)continue;
      var m=core.find(function(c){return c.name===u.name;});
      if(!m)continue;
      if(u.currentState&&u.currentState!==m.currentState){m.currentState=u.currentState;api('PUT','/api/chars/'+m.id,{currentState:u.currentState});}
      if(u.status&&u.status!==m.status){m.status=u.status;api('PUT','/api/chars/'+m.id,{status:u.status});}
    }
  }catch(e){}
  _charUpdatePending=false;
}
'''

# Insert autoUpdateCharStates before init
c = c.replace("function init(){", state_js + "\nfunction init(){")

# Wire it into saveChapter (find saveChapter and add autoUpdate)
c = c.replace(
    "toast('\\ud83d\\udcbe \\u5df2\\u4fdd\\u5b58','success',1200);",
    "toast('\\ud83d\\udcbe \\u5df2\\u4fdd\\u5b58','success',1200);\\n  if(content&&content.length>200)autoUpdateCharStates(content);"
)

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Batch 5 done')
