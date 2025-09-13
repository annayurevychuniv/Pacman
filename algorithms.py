from collections import deque

def _rebuild(goal, parent):
    if goal not in parent:
        return []
    cur = goal
    path = []
    while cur is not None:
        path.append(cur)
        cur = parent.get(cur)
    path.reverse()
    return path

def bfs(start, goal, grid, R, C):
    q = deque([start]); parent = {start: None}
    found = False
    while q:
        v = q.popleft()
        if v == goal:
            found = True
            break
        for d in [(-1,0),(1,0),(0,-1),(0,1)]:
            u = (v[0]+d[0], v[1]+d[1])
            if 0 <= u[0] < R and 0 <= u[1] < C and u not in parent:
                if grid[u[0]][u[1]] == 0:
                    q.append(u); parent[u] = v
    return _rebuild(goal, parent) if found else []

def greedy(start, goal, grid, R, C):
    def h(a,b): return abs(a[0]-b[0]) + abs(a[1]-b[1])
    open_set = [start]; parent = {start: None}
    closed = set()
    reached = False
    while open_set:
        cur = min(open_set, key=lambda x: h(x, goal))
        open_set.remove(cur)
        if cur == goal:
            reached = True
            break
        closed.add(cur)
        for d in [(-1,0),(1,0),(0,-1),(0,1)]:
            u = (cur[0]+d[0], cur[1]+d[1])
            if 0 <= u[0] < R and 0 <= u[1] < C and grid[u[0]][u[1]] == 0:
                if u in closed or u in parent:
                    continue
                parent[u] = cur
                open_set.append(u)
    return _rebuild(goal, parent) if reached else []
