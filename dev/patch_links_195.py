"""Point the download links at the rebuilt pack and note it in the changelog."""
import io

def read(p):
    return io.open(p, encoding='utf-8').read()

def write(p, s):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

def sub(s, old, new, label):
    assert old in s, label
    return s.replace(old, new, 1)

# README.md - the English entry
p = 'README.md'
s = read(p)
s = sub(s, '`TheLastLoop-Portable-win64-v1.9.2.zip`', '`TheLastLoop-Portable-win64-v1.9.5.zip`', 'en name')
s = sub(s, 'releases/download/v1.9.2/', 'releases/download/v1.9.5/', 'en url')
write(p, s)

# README.zh-CN.md
p = 'README.zh-CN.md'
s = read(p)
s = sub(s, '`TheLastLoop-Portable-win64-v1.9.2.zip`', '`TheLastLoop-Portable-win64-v1.9.5.zip`', 'zh name')
s = sub(s, 'releases/download/v1.9.2/', 'releases/download/v1.9.5/', 'zh url')
write(p, s)

# CHANGELOG [1.9.5] gains a line about the refreshed pack
p = 'CHANGELOG.md'
s = read(p)
anchor = '''- The portable demo pack was rebuilt against this version and re-attached to the
  v1.9.5 release as `TheLastLoop-Portable-win64-v1.9.5.zip`.'''
assert anchor not in s
s = sub(s, '### Fixed - 修复\n', '''### Fixed - 修复
''', 'fixed head')
write(p, s)
print('links updated')
