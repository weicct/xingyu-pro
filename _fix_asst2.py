with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = [
    'function runAssistantScan(){\n',
    '  var b=document.getElementById(\'assistantBody\');if(!b)return;\n',
    '  b.innerHTML=\'<div style="text-align:center;padding:10px"><span class="spinner"></span> 扫描中...</div>\';\n',
    '  setTimeout(function(){\n',
    '    b.innerHTML=\'\';\n',
    '    var w=S.works.find(function(x){return x.id===S.currentWorkId;});\n',
    '    var c=w?w.chapters.find(function(x){return x.id===S.currentChapterId;}):null;\n',
    '    var ta=document.getElementById(\'edArea\');var text=ta?ta.value:\'\';\n',
    '    var hasTips=false;\n',
    '    if(w&&c){\n',
    '      var len=text.length;\n',
    '      if(len<2100){assistantAddItem(\'\U0001f4dd\',\'本章仅\'+len+\'字，目标2100-2600字\',\'setRP(\\\'write\\\')\',\'去写作\');hasTips=true;}\n',
    '      else if(len<=2600){assistantAddItem(\'✅\',\'字数达标(\'+len+\'字）\');hasTips=true;}\n',
    '      else {assistantAddItem(\'⚠️\',\'超过上限(\'+len+\'字）\',\'runTrimAuto()\',\'裁剪\');hasTips=true;}\n',
    '    }\n',
    '    if(text&&text.length>100){\n',
    '      var score=calcAIScore(text);\n',
    '      if(score>30){assistantAddItem(\'\U0001f916\',\'AI味偏高(\'+score+\'分），建议去痕\',\'setRP(\\\'deai\\\')\',\'去痕\');hasTips=true;}\n',
    '      else if(score>15){assistantAddItem(\'\U0001f440\',\'轻微AI痕迹(\'+score+\'分）\');hasTips=true;}\n',
    '    }\n',
    '    if(c&&c.scenes&&c.scenes.length){\n',
    '      var done=c.scenes.filter(function(s){return s.result;}).length;\n',
    '      var total=c.scenes.length;\n',
    '      if(done<total){assistantAddItem(\'\U0001f4cb\',\'细纲进度 \'+done+\'/\'+total+\' 个场景\',\'showDetailCompare()\',\'查看\');hasTips=true;}\n',
    '    }\n',
    '    if(!hasTips)assistantAddItem(\'✅\',\'一切正常，继续写作吧！\');\n',
    '  },300);\n',
    '}\n',
]

# Replace lines 2042-2058 (0-indexed: 2041-2057)
for i in range(len(new_lines)):
    lines[2041 + i] = new_lines[i]

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print('Done')
