import re

with open('src/templates/normal.py', 'r') as f:
    content = f.read()

pattern = re.compile(r'if self\.(is_[a-z0-9_]+):.*?LAYERS\.([A-Z0-9_]+)', re.DOTALL)
matches = pattern.findall(content)
for match in matches:
    print(match)
