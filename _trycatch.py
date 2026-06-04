with open('G:\\xingyu-pro\\public\\index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Find initSceneMode function
idx = c.find('function initSceneMode(){')
if idx >= 0:
    # Add try{ at the start of the function body
    body_start = c.find('{', idx) + 1
    c = c[:body_start] + 'try{' + c[body_start:]

    # Find the matching closing }
    # The function ends before renderScenePanel/function renderScenePanel
    fn_end = c.find('function renderScenePanel', idx)
    if fn_end < 0:
        fn_end = c.find('\nfunction ', idx + 200)

    if fn_end > 0:
        # Find the last } before fn_end that matches initSceneMode
        # Go backwards from fn_end to find the top-level }
        brace_count = 0
        for i in range(fn_end-1, idx, -1):
            if c[i] == '}': brace_count += 1
            elif c[i] == '{': brace_count -= 1
            if brace_count == 0 and i < fn_end:
                # Insert catch before this }
                c = c[:i] + '}catch(e){toast(\"场景模式启动失败\",\"error\")}' + c[i:]
                break
        print('Added try/catch to initSceneMode')
    else:
        print('Could not find function end')

with open('G:\\xingyu-pro\\public\\index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print('Done')
