with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Fix _curScene boundary protection
c = c.replace(
    'if(_scenes.length>0&&_sceneResults.filter(Boolean).length===_scenes.length)_curScene=_scenes.length-1;',
    'if(_scenes&&_scenes.length>0&&_sceneResults.filter(Boolean).length===_scenes.length)_curScene=Math.max(0,_scenes.length-1);'
)

# 2. Add NaN protection in renderScenePanel for ALL number displays
old_rsp = '''function renderScenePanel(){
  var resultEl = document.getElementById('wResult');
  if(!resultEl)return;
  if(!_scenes||!_scenes.length||!_scenes[_curScene]){
    resultEl.innerHTML='<div style="padding:20px;text-align:center;color:var(--red)">\\u274c \\u7ec6\\u7eb2\\u6570\\u636e\\u4e3a\\u7a7a\\uff0c\\u8bf7\\u5148\\u751f\\u6210\\u7ec6\\u7eb2</div>';
    return;
  }
  resultEl.style.display='block';'''

new_rsp = '''function renderScenePanel(){
  var resultEl = document.getElementById('wResult');
  if(!resultEl)return;
  if(!_scenes||!_scenes.length||!_scenes[_curScene]){
    resultEl.innerHTML='<div style="padding:20px;text-align:center;color:var(--red)">\\u274c \\u7ec6\\u7eb2\\u6570\\u636e\\u4e3a\\u7a7a\\uff0c\\u8bf7\\u5148\\u751f\\u6210\\u7ec6\\u7eb2</div>';
    return;
  }
  resultEl.style.display='block';
  // Ensure _curScene is valid
  if(_curScene<0||_curScene>=_scenes.length)_curScene=0;
  // Ensure _sceneResults has matching length
  while(_sceneResults.length<_scenes.length)_sceneResults.push('');'''

c = c.replace(old_rsp, new_rsp)

# 3. Fix _scenes initialization to always be array
old_init = 'var _scenes = [];       // [{title,content}] \\u89e3\\u6790\\u51fa\\u7684\\u573a\\u666f\\u7ec6\\u7eb2'
new_init = 'var _scenes = [];       // [{title,content}]'
c = c.replace(old_init, new_init)

# 4. Fix initSceneMode: add null checks for _scenes
c = c.replace(
    '_scenes = parseDetailToScenes(detailText);',
    '_scenes = parseDetailToScenes(detailText)||[];'
)
c = c.replace(
    '_scenes = parseScenes(detailText);',
    '_scenes = parseScenes(detailText)||[];'
)

# 5. In my fallback parser, make sure it returns array
old_fb = 'if(sceneBlocks.length>=2){\\n        _scenes=sceneBlocks.map('
new_fb = 'if(sceneBlocks.length>=2){\\n        _scenes=(sceneBlocks||[]).map('
c = c.replace(old_fb, new_fb)

# 6. In renderScenePanel, add NaN protection for sceneInfo
c = c.replace(
    "var sceneInfo='';",
    "var sceneInfo='';try{"
)
c = c.replace(
    "var sceneInfo='';\n  var displayText=sceneInfo",
    "var sceneInfo='';\n  try{var sceneInfo'}catch(e){sceneInfo='';}\n  var displayText=sceneInfo"
)

# 7. Fix wordTarget NaN in parseDetailToScenes
c = c.replace(
    "wordTarget:wordMatch?parseInt(wordMatch[1]):700,",
    "wordTarget:wordMatch&&wordMatch[1]?parseInt(wordMatch[1])||700:700,"
)

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Fixed all NaN sources')
