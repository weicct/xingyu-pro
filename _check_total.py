import re
with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()
# Count from view-outline OPENING to view-arena OPENING (inclusive of opening, exclusive of closing)
idx_start = c.find('<div class="view" id="view-outline">')
idx_end = c.find('<div class="view" id="view-arena">', idx_start)
if idx_start >= 0 and idx_end > idx_start:
    section = c[idx_start:idx_end]
    o = section.count('<div')
    cl = section.count('</div>')
    print(f'Full section (with opening tag): {o} opens, {cl} closes, diff={o-cl}')
    # Also check: does view-outline have its closing </div>?
    # The closing should be the last </div> in the section
    if cl > o:
        print(f'One extra </div> - view-outline has a close, which is correct')
    elif o == cl:
        print(f'Balanced - view-outline is NOT closed (missing </div>)')
