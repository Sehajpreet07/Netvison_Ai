import re

with open('scripts/generate_easy_docs.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace all non-latin1 characters
content = content.replace('\u2014', '--')
content = content.replace('\u2013', '-')
content = content.replace('\u2019', "'")
content = content.replace('\u2018', "'")
content = content.replace('\u201c', '"')
content = content.replace('\u201d', '"')
content = content.replace('\u2022', '*')
content = content.replace('\u2192', '->')
content = content.replace('\u00a0', ' ')
content = content.replace('\u25ba', '>')
content = content.replace('\u2713', 'OK')

with open('scripts/generate_easy_docs.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Unicode cleanup done')
