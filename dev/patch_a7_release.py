import io

p = 'dev/release.py'
s = io.open(p, encoding='utf-8').read()

notes = '''NOTES_160 = """## The Last Loop 1.6.0 / 末班环线 1.6.0

### The adversaries stop playing the same game every run / 对手不再每局一模一样

* **Tempers** (`temper/2`, `draw_tempers/0`): every run the Warden and the Scavenger draw
  `bold`, `patient` or `methodical`. The temper decides the order in which
  `goal_candidates/1` offers the planner its three goals - the joint plan first, or the car's
  own goal first, or the joint plan last - so the same world is approached differently from
  one run to the next. `status.` shows both tempers.
* **Idle sweeps** (`idle_round/0`, `idle_sweep/1`): a car whose plan is used up no longer
  stands still; it cruises to a neighbouring open station with probability 0.55.
* Both draws come from SWI-Prolog's global random stream, so a fixed seed is still
  reproducible to the byte.

### Fixed demonstrations re-pinned / 固定演示重新定种

The extra draws moved the random stream, so the four scenarios were re-pinned and every
document, the transcript and the report were updated:

| `demo(...)` | seed | result |
|---|---|---|
| `win` | 1 | win, 9/24 turns, power 14, **201** |
| `lose` | 2 | fuse stolen, 9/24 turns, **25** |
| `recover` | 4 | one seizure survived, 12/24 turns, **163** |
| `deadline` | 6 | deadline, 24/24 turns, **5** |

* `transcript.txt` regenerated: each session is now a clean start, so its three scores
  (201 / 163 / 25) match the demonstrations exactly.
* `tests/test_lastloop.pl`: 37 cases, including `the_temper_decides_which_goal_comes_first`.

---

* **脾气**（`temper/2`）：每局给两台车抽 `bold` / `patient` / `methodical`，决定
  `goal_candidates/1` 把哪个目标先递给规划器（联合计划优先 / 别人优先 / 自己优先）；
  `status.` 里能看到两台车的脾气。
* **扫线**（`idle_round/0`）：计划用尽的车有 55% 概率开往相邻开放站点，不再原地不动。
* 两次抽取都走全局随机流，固定种子仍然逐位可复现，只是四套演示的种子重新定成
  1 / 2 / 6 / 4，分数变成 201 / 25 / 163 / 5；`transcript.txt` 与所有文档同步更新。
"""


'''

anchor = "NOTES_150 = \"\"\"## The Last Loop 1.5.0"
assert s.count(anchor) == 1
s = s.replace(anchor, notes + anchor)

old_create = "    create('v1.5.0', '1.5.0 - run-time files leave the checkout / 运行产物离开源码树', NOTES_150, tk)"
new_create = ("    create('v1.6.0', '1.6.0 - adversaries with tempers / 对手的脾气', NOTES_160, tk)\n"
              + old_create)
assert s.count(old_create) == 1
s = s.replace(old_create, new_create)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
