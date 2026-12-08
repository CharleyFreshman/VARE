import importlib.util
from pathlib import Path

ROOT = Path(r"d:\TraeCN\Garth\VARE\benchmark\tasks")


def load(tid, name="task_impl"):
    p = ROOT / tid / "solution" / (name + ".py")
    spec = importlib.util.spec_from_file_location(tid + "_sol", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m47 = load("task_047")
for g in ([[1]], [[1, 0]], [[1, 0, 0]], [[1, 1, 0]], [[1, 0], [0, 1]],
          [[0, 1, 1, 0], [0, 1, 1, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]],
          [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0]],
          [[1, 1, 0], [0, 1, 0]]):
    print("life", g, "->", m47.life_step(g))

print()
m48 = load("task_048")
print("split(5,3)", [m48.split(5, 3, i) for i in range(3)])
print("split(2,5)", [m48.split(2, 5, i) for i in range(5)])
print("split(0,3)", [m48.split(0, 3, i) for i in range(3)])
print("split(7,7)", [m48.split(7, 7, i) for i in range(7)])
print("blocks(5,13,2,4)", m48.blocks(5, 13, 2, 4))
print("blocks(3,7,3,3)", m48.blocks(3, 7, 3, 3))
print("blocks(1,1,1,1)", m48.blocks(1, 1, 1, 1))
print("blocks(4,4,2,3)", m48.blocks(4, 4, 2, 3))

print()
m49 = load("task_049")
print("n(1,1,0)", m49.neighbours(1, 1, 0))
print("n(1,3,0)", m49.neighbours(1, 3, 0))
print("n(2,2,0)", m49.neighbours(2, 2, 0))
for r in range(6):
    print("n(2,3,%d)" % r, m49.neighbours(2, 3, r))
print("n(3,4,5)", m49.neighbours(3, 4, 5))
print("n(2,1,1)", m49.neighbours(2, 1, 1))
