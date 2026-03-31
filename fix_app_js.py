with open(r'a:\Book_test\frontend\src\app.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 找到并替换borrow_count的那一行
old_line = "                                borrow_count: book.ratings_count || 0,"
new_line = "                                borrow_count: book.borrow_count || 0,"

if old_line in content:
    content = content.replace(old_line, new_line)
    print('Found and replaced the line!')
else:
    print('Could not find the line. Let me search for similar lines...')
    # 尝试搜索更通用的模式
    import re
    pattern = r'borrow_count:\s*book\.ratings_count\s*\|\|\s*0,'
    matches = re.findall(pattern, content)
    if matches:
        print(f'Found {len(matches)} matches with regex')
        content = re.sub(pattern, new_line, content)
    else:
        print('No matches found')

with open(r'a:\Book_test\frontend\src\app.js', 'w', encoding='utf-8') as f:
    f.write(content)

print('File updated successfully!')
