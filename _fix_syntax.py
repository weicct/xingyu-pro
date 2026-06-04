with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Fix the broken string
c = c.replace("saveCharDrawer(''+c.id+'')", "saveCharDrawer('"+ "'" + "+c.id+" + "'" + "')")

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Fixed')
