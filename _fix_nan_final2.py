with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Use actual characters, not escape sequences
new_line = "    var _slen=(_scenes&&_scenes.length)||0;var _dcount=(_sceneResults&&_sceneResults.filter(Boolean).length)||0;statusEl.innerHTML='\U0001f3ac 场景模式：共'+_slen+'个场景'+(_dcount?'，已完成'+_dcount+'个':'，逐场景生成合并');\n"
lines[3327] = new_line

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print('Fixed')
