with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# The duplicated orphan lines after ssClose function
# Target: the extra "  if(_ssIsGenerating){...}" block after ssClose()
old = '''function ssClose(){
  if(_ssIsGenerating){if(!confirm('正在生成中，确认关闭？'))return;}
  closeModal('short-story');
}

  if(_ssIsGenerating){if(!confirm('正在生成中，确认关闭？'))return;}
  closeModal('short-story');
}'''

new = '''function ssClose(){
  if(_ssIsGenerating){if(!confirm('正在生成中，确认关闭？'))return;}
  closeModal('short-story');
}'''

if old in content:
    content = content.replace(old, new)
    with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed')
else:
    print('Pattern not found, trying with tabs...')
    # Try tab indentation
    old_tab = old.replace('  ', '\t')
    if old_tab in content:
        content = content.replace(old_tab, new)
        with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print('Fixed with tabs')
    else:
        print('Still not found')
