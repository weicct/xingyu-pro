with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

line = lines[3327]  # 0-indexed, line 3328
print(f'Line length: {len(line)}')
print(f'Contains try: {"try" in line}')
print(f'Contains catch: {"catch" in line}')
print(f'Contains _scenes: {"_scenes" in line}')

if 'try' in line and 'catch' in line and '_scenes' in line:
    # This is the line we need to fix
    new_line = "    var _slen=(_scenes&&_scenes.length)||0;var _dcount=(_sceneResults&&_sceneResults.filter(Boolean).length)||0;statusEl.innerHTML='\\U0001f3ac \\u573a\\u666f\\u6a21\\u5f0f\\uff1a\\u5171'+_slen+'\\u4e2a\\u573a\\u666f'+(_dcount?'\\uff0c\\u5df2\\u5b8c\\u6210'+_dcount+'\\u4e2a':'\\uff0c\\u9010\\u573a\\u666f\\u751f\\u6210\\u5408\\u5e76');\\n"
    lines[3327] = new_line
    print('Fixed line 3328')

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print('Done')
