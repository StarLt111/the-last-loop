import io

p = 'docs/IMPROVEMENTS.md'
s = io.open(p, encoding='utf-8').read()
old = '扩展到 `intercept/escape` 模式。'
new = (
    '扩展到 `intercept/escape` 模式。\n\n'
    '**实际实现（1.6.0）**：没有去比较“同成本计划”（pyperplan 只给一条），而是给每台车抽一个\n'
    '`temper`（`bold` / `patient` / `methodical`），由它决定 `goal_candidates/1` 递交给规划器的\n'
    '三个目标的顺序；另外计划用尽时不再原地不动，`idle_sweep/1` 以 55% 概率开往相邻开放站点。\n'
    '两者都走 SWI 的全局随机流，所以 `start(win).` 这类固定种子仍逐位可复现——只是四套演示的\n'
    '种子被重新定成了 1 / 2 / 6 / 4。`tests/test_lastloop.pl` 新增\n'
    '`the_temper_decides_which_goal_comes_first`，总数 37 例。\n'
)
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched', p)
