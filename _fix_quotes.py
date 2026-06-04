with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Fix the broken onclick quotes
c = c.replace(
    "updateFSStatus(\\\\'"+f.id+"\\\\')",
    "updateFSStatus('"+f.id+"')"
)
c = c.replace(
    "'+f.id+'\\\\')",
    "+f.id+'))"
)
# Also try the actual broken patterns from the file
c = c.replace('\\\\'\\'', "'\\'")
c = c.replace("'+f.id+'\\\\')", "+f.id+'))")

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Done')
