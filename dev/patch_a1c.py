import io, re

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\lastloop.pl'
s = io.open(p, encoding='utf-8').read()

start = s.index('/* Setbacks: the first few seizures')
end = s.index("setback(_) :-\n    (   game_over(_) -> true ; assertz(game_over(caught)) ).\n")
end += len("setback(_) :-\n    (   game_over(_) -> true ; assertz(game_over(caught)) ).\n")
block = s[start:end]
s = s[:start] + s[end:]

# reinsert after the last apply_action clause (extract), just before legality
anchor = '/* --- legality: an independent re-implementation of the PDDL'
i = s.index(anchor)
s = s[:i] + block + '\n' + s[i:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('setback moved')
