"""Smart Task Scheduler
- بيرتب المهام حسب الاعتماديات (Topological Sort)
- بيحسب الديدلاين الفعلي (لو مهمة B معتمدة على A، يبقى A لازم تخلص بدري)
- بيختار الأهم/الأقرب ديدلاين أول، ويحذر من المهام المتأخرة
تشغيل:  python smart_task_scheduler.py [tasks.json]
"""
import heapq
import json
import sys
from dataclasses import dataclass, field

HOURS_PER_DAY = 8
DAY_START = 9  # الشغل يبدأ 9 الصبح


@dataclass
class Task:
    name: str
    duration: int                 # بالساعات
    deadline: int                 # ساعات شغل من بداية المشروع
    priority: int = 3             # 1 (قليل) -> 5 (عالي)
    deps: list = field(default_factory=list)


def fmt(t):
    day, hour = divmod(t, HOURS_PER_DAY)
    return f"Day {day + 1} {DAY_START + hour:02d}:00"


def topo_order(tasks):
    """Kahn's algorithm. بيرجع ترتيب أو بيرمي خطأ لو فيه دايرة."""
    indeg = {n: len(t.deps) for n, t in tasks.items()}
    children = {n: [] for n in tasks}
    for n, t in tasks.items():
        for d in t.deps:
            if d not in tasks:
                raise ValueError(f"المهمة '{n}' معتمدة على '{d}' وهي مش موجودة")
            children[d].append(n)
    return indeg, children


def effective_deadlines(tasks, children):
    """الديدلاين الفعلي = أقل من ديدلاينها ومن (ديدلاين اللي معتمدين عليها - مدتهم)."""
    eff = {}

    def calc(n):
        if n in eff:
            return eff[n]
        d = tasks[n].deadline
        for c in children[n]:
            d = min(d, calc(c) - tasks[c].duration)
        eff[n] = d
        return d

    for n in tasks:
        calc(n)
    return eff


def schedule(task_list):
    tasks = {t.name: t for t in task_list}
    indeg, children = topo_order(tasks)
    eff = effective_deadlines(tasks, children)

    ready = [(eff[n], -tasks[n].priority, n) for n, d in indeg.items() if d == 0]
    heapq.heapify(ready)

    clock, plan = 0, []
    while ready:
        _, _, n = heapq.heappop(ready)
        t = tasks[n]
        start, end = clock, clock + t.duration
        plan.append((t, start, end, end > t.deadline))
        clock = end
        for c in children[n]:
            indeg[c] -= 1
            if indeg[c] == 0:
                heapq.heappush(ready, (eff[c], -tasks[c].priority, c))

    if len(plan) != len(tasks):
        stuck = [n for n, d in indeg.items() if d > 0]
        raise ValueError(f"فيه اعتماديات دايرية بين: {', '.join(stuck)}")
    return plan


def print_plan(plan):
    print(f"{'#':<3}{'Task':<20}{'Start':<16}{'End':<16}{'Prio':<6}Status")
    for i, (t, s, e, late) in enumerate(plan, 1):
        status = f"LATE by {e - t.deadline}h" if late else "on time"
        print(f"{i:<3}{t.name:<20}{fmt(s):<16}{fmt(e):<16}{t.priority:<6}{status}")
    late = [p for p in plan if p[3]]
    total = plan[-1][2]
    print(f"\nإجمالي الوقت: {total} ساعة شغل ({total / HOURS_PER_DAY:.1f} يوم)")
    print("كل المهام في ميعادها ✔" if not late else f"تحذير: {len(late)} مهمة هتتأخر ✖")


def load(path):
    with open(path, encoding="utf-8") as f:
        return [Task(**item) for item in json.load(f)]


DEMO = [
    Task("Design database", 6, 16, 5),
    Task("Build API", 10, 32, 5, ["Design database"]),
    Task("Build UI", 12, 40, 4, ["Design database"]),
    Task("Write tests", 6, 44, 3, ["Build API"]),
    Task("Integrate UI+API", 5, 48, 5, ["Build API", "Build UI"]),
    Task("Documentation", 4, 56, 2, ["Integrate UI+API"]),
    Task("Deploy", 3, 60, 5, ["Write tests", "Integrate UI+API"]),
]


def main():
    tasks = load(sys.argv[1]) if len(sys.argv) > 1 else DEMO
    try:
        print_plan(schedule(tasks))
    except ValueError as e:
        print("خطأ:", e)


if __name__ == "__main__":
    main()
