# Task ids used in the study (MBPP, `full` config, `test` split)

`tasks.jsonl` and `tasks_fresh.jsonl` were created in Colab and were not saved, so they are not in this repository.
Recreate them with (needs internet, `pip install datasets`):

```bash
python main.py prepare                                   # 20 original tasks, seed 42 -> data/tasks.jsonl
python main.py prepare --seed 43 --exclude data/tasks.jsonl --out data/tasks_fresh.jsonl   # 20 new tasks
```

Check the result against these ids (taken from the result files):

- Original 20 (seed 42): [23, 26, 27, 55, 58, 63, 68, 82, 122, 125, 136, 151, 227, 290, 313, 338, 357, 388, 390, 467]
- Fresh 20 (seed 43, disjoint): [20, 33, 66, 92, 169, 212, 213, 245, 256, 260, 279, 287, 321, 332, 337, 371, 384, 385, 420, 435]
