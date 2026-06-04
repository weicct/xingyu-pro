with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Save-time learning: detect patterns when user manually edits
learn_js = '''
// 学习手动修改规律
var _learnPending=false;
async function autoLearnFromEdits(ch,newContent){
  if(_learnPending||!ch.contentOld||!newContent||ch.contentOld===newContent)return;
  var oldS=ch.contentOld.slice(0,1500);
  var newS=newContent.slice(0,1500);
  if(oldS===newS)return;
  _learnPending=true;
  try{
    var res=await api('POST','/api/ai',{messages:[{role:'system',content:'\\u6bd4\\u8f83\\u4ee5\\u4e0b\\u539f\\u6587\\u548c\\u4fee\\u6539\\u540e\\u7684\\u5dee\\u5f02\\uff0c\\u63d0\\u70bc\\u6700\\u591a2\\u6761\\u53ef\\u64cd\\u4f5c\\u7684\\u5199\\u4f5c\\u89c4\\u5219\\u3002\\u53ea\\u8f93\\u51faJSON\\u6570\\u7ec4\\uff1a[{"content":"\\u89c4\\u5219\\u5185\\u5bb9","category":"\\u53bbAI\\u75d5\\u8ff9"}]\\u3002\\u5982\\u679c\\u65e0\\u89c4\\u5f8b\\u8f93\\u51fa[]\\u3002'},{role:'user',content:'\\u539f\\u6587\\uff1a\\n'+oldS+'\\n\\n\\u4fee\\u6539\\u540e\\uff1a\\n'+newS}],max_tokens:400});
    var rules=res.content?safeJSONParse(res.content,[]):[];
    for(var i=0;i<rules.length;i++){
      var r=rules[i];if(!r.content||r.content.length<5)continue;
      var exists=S.rules&&S.rules.find(function(x){return x.name&&x.name.indexOf(r.content.slice(0,10))>=0;});
      if(!exists&&window.__rulePost){
        window.__rulePost(r.content,r.category||'\\u53bbAI\\u75d5\\u8ff9');
      }
    }
  }catch(e){}
  _learnPending=false;
}
// Rule creation helper
if(!window.__rulePost)window.__rulePost=function(content,category){
  api('POST','/api/rules',{name:'\\u81ea\\u5b66\\u4e60\\u00b7'+content.slice(0,16)+'...',content:content,category:category||'\\u53bbAI\\u75d5\\u8ff9',tier:'daily',appliesTo:['deai'],usageCount:0,pinned:false}).then(function(r){
    if(!S.rules)S.rules=[];S.rules.push(r);
  });
};
'''

# Insert before autoUpdateCharStates
c = c.replace("var _charUpdatePending=false;", learn_js + "\nvar _charUpdatePending=false;")

# Wire into saveChapter
old_save = "ch.contentOld=content;"
new_save = "ch.contentOld=content;\n  if(ch.content!==ch.contentOld&&Math.random()<0.15)autoLearnFromEdits(ch,content);"
c = c.replace(old_save, new_save)

# 2. Immersive mode: toggle button in top bar + CSS
# Add button after the theme toggle
c = c.replace(
    'title="主题" style="font-size:14px;padding:3px 6px" id="themeToggleBtn">\\ud83c\\udf19</button>',
    'title="主题" style="font-size:14px;padding:3px 6px" id="themeToggleBtn">\\ud83c\\udf19</button><button class="tnav-btn" onclick="toggleImmersive()" title="\\u6c89\\u6d78\\u6a21\\u5f0f" style="font-size:14px;padding:3px 6px" id="immersiveBtn">\\ud83d\\udd32</button>'
)

# Add immersive function and CSS
immersive_css = '.immersive .ch-panel,.immersive .rp{width:0!important;min-width:0!important;overflow:hidden!important;padding:0!important;border:none!important;opacity:0}'
c = c.replace('*{margin:0;padding:0;box-sizing:border-box}', '*{margin:0;padding:0;box-sizing:border-box}' + immersive_css)

immersive_js = 'function toggleImmersive(){var b=document.body;b.classList.toggle(\'immersive\');var btn=document.getElementById(\'immersiveBtn\');if(btn)btn.textContent=b.classList.contains(\'immersive\')?\'\\ud83d\\udd33\':\'\\ud83d\\udd32\';}'
c = c.replace("function init(){", immersive_js + "\nfunction init(){")

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Batch 7 done')
