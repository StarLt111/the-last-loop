import io

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\lastloop.pl'
s = io.open(p, encoding='utf-8').read()

def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new, 1)

# read_soln: an empty plan is a real answer ("the goal already holds")
sub('''    (   Actions0 == [] -> fail ; Actions = Actions0 ).''',
    '''    Actions = Actions0.''')

# try_goals: an empty plan means the goal already holds, so try the next
# candidate goal instead of accepting a plan that does nothing.
sub('''        (   Actions0 == []
        ->  Actions = [],
            note('The planner reports that ~w already holds.', [Goal])
        ;   Actions = Actions0,''',
    '''        (   Actions0 == []
        ->  note('The planner reports that ~w already holds; trying the next goal.', [Goal]),
            try_goals(Rest, Actions, Goal)
        ;   Actions = Actions0,''')

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('empty-plan handling fixed')
