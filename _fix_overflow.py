with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8', errors='replace') as f:
    lines = f.readlines()

# Find the line after the assistant function ends
for i in range(2060, 2100):
    if i < len(lines):
        line = lines[i].strip()
        if line == '}':
            # Check if the NEXT line has showChDetailOutline's content without declaration
            if i+1 < len(lines) and 'return false' in lines[i+1]:
                print(f'Insert missing functions after line {i+1}')
                insert = [
                    '\nfunction toggleImmersive(){var b=document.body;b.classList.toggle(\'immersive\');var btn=document.getElementById(\'immersiveBtn\');if(btn)btn.textContent=b.classList.contains(\'immersive\')?\'\U0001f533\':\'\U0001f532\';}\n',
                    'function showChDetailOutline(id){\n',
                    '  var w=S.works.find(function(x){return x.id===S.currentWorkId;});if(!w)return;\n',
                    '  var ci=(w.chapters||[]).findIndex(function(c){return c.id===id;});if(ci<0)return;\n',
                ]
                for j, ln in enumerate(insert):
                    lines.insert(i+1+j, ln)
                break

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print('Fixed')
