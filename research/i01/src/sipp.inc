// Safe Interval Path Planning (Phillips & Likhachev, 2011).
// No explicit wait edges. A safe interval admits waiting through its right
// endpoint.
Plan independent;
Path low(int a, const Plan &p, int higher, const vector<Ban> &bs = {},
         int maxcost = INT_MAX) {
  if (higher && bs.empty() && !independent.empty() && !independent[a].empty()) {
    const auto &r = independent[a];
    if ((int)r.size() - 1 > maxcost)
      return {};
    bool clear = true;
    for (int b = 0; b < k && clear; b++)
      if (higher >> b & 1) {
        for (int t = 1; t < (int)max(r.size(), p[b].size()); t++)
          if (at(r, t) == at(p[b], t) ||
              (at(r, t - 1) == at(p[b], t) && at(r, t) == at(p[b], t - 1))) {
            clear = false;
            break;
          }
      }
    if (clear)
      return r;
  }
  const auto &d = m.distances(ids[a]);
  int s = orig[a].front(), g = orig[a].back();
  constexpr int INF = 100000000;
  struct Interval {
    int l, r, first;
  };
  struct Node {
    int x, t, prev;
  };
  unordered_map<int, vector<int>> extra;
  unordered_map<int, int> terminal;
  for (int b = 0; b < k; b++)
    if (higher >> b & 1) {
      for (int t = 0; t < (int)p[b].size(); t++)
        extra[p[b][t]].push_back(t);
      terminal[p[b].back()] = int(p[b].size()) - 1;
    }
  for (auto c : bs)
    if (c.i == a && c.u < 0)
      extra[c.v].push_back(c.t);
  unordered_map<int, vector<Interval>> cache;
  auto intervals = [&](int x) -> vector<Interval> & {
    auto [it, fresh] = cache.try_emplace(x);
    auto &ans = it->second;
    if (!fresh)
      return ans;
    vector<int> blocked;
    int lastsafe = INF;
    for (auto [i, t] : m.visits[x])
      if (!m.freeAgent[i]) {
        blocked.push_back(t);
        if (t + 1 == (int)m.parent[i].size())
          lastsafe = min(lastsafe, t - 1);
      }
    if (terminal.count(x))
      lastsafe = min(lastsafe, terminal[x] - 1);
    if (extra.count(x))
      blocked.insert(blocked.end(), extra[x].begin(), extra[x].end());
    sort(blocked.begin(), blocked.end());
    int l = 0;
    for (int t : blocked) {
      if (t > lastsafe)
        break;
      if (l < t)
        ans.push_back({l, t - 1, INF});
      l = t + 1;
    }
    if (l <= lastsafe)
      ans.push_back({l, lastsafe, INF});
    return ans;
  };
  using Key = array<int, 4>;
  priority_queue<Key, vector<Key>, greater<Key>> open;
  if (intervals(s).empty() || intervals(s)[0].l > 0)
    return {};
  vector<Node> nodes{{s, 0, -1}};
  intervals(s)[0].first = 0;
  open.push({d[s], 0, 0, 0});
  int pops = 0;
  while (!open.empty()) {
    auto [f, neg, j, ix] = open.top();
    open.pop();
    auto [x, t, prev] = nodes[j];
    auto here = intervals(x)[ix];
    if (here.first != t)
      continue;
    if (f > maxcost)
      return {};
    if (x == g && here.r == INF) {
      Path r(t + 1);
      for (; j >= 0; j = nodes[j].prev) {
        int begin = nodes[j].t;
        fill(r.begin() + begin, r.begin() + t + 1, nodes[j].x);
        t = begin - 1;
      }
      return r;
    }
    if (++pops > llcap) {
      cut++;
      return {};
    }
    for (int y : m.adj[x])
      if (x != y && t + 1 + d[y] <= maxcost) {
        auto &dest = intervals(y);
        for (int iy = 0; iy < (int)dest.size(); iy++) {
          auto &b = dest[iy];
          if (b.l > here.r + 1)
            break;
          int end = min({b.r, here.r + 1, b.first - 1, maxcost - d[y]});
          for (int u = max(t + 1, b.l); u <= end; u++) {
            int z = m.fixed(x, u);
            if (z >= 0 && z == m.fixed(y, u - 1))
              continue;
            bool ok = true;
            for (int i = 0; i < k; i++)
              if ((higher >> i & 1) && at(p[i], u) == x &&
                  at(p[i], u - 1) == y) {
                ok = false;
                break;
              }
            for (auto c : bs)
              if (c.i == a && c.u == x && c.v == y && c.t == u) {
                ok = false;
                break;
              }
            if (!ok)
              continue;
            b.first = u;
            open.push({u + d[y], -u, (int)nodes.size(), iy});
            nodes.push_back({y, u, j});
            break;
          }
        }
      }
  }
  exhaust++;
  return {};
}
