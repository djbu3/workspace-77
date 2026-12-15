// Controlled reference implementations of space-time A*, PP, PBS and standard
// CBS. Grid cells are row-major. Local agent IDs index the sorted free set.
#include <bits/stdc++.h>
#include <nlohmann/json.hpp>
using namespace std;
using J = nlohmann::json;
using Path = vector<int>;
using Plan = vector<Path>;
int at(const Path &p, int t) { return p[min<int>(t, p.size() - 1)]; }
int sumcost(const Plan &p) {
  int s = 0;
  for (auto &r : p)
    s += int(r.size()) - 1;
  return s;
}
struct Ban {
  int i, t, u, v;
}; // u=-1 forbids a vertex
struct Clash {
  int a = -1, b = -1, t = -1;
  bool edge = false;
};
Clash first(const Plan &p) {
  int h = 0;
  for (auto &r : p)
    h = max(h, int(r.size()));
  for (int t = 1; t < h; t++)
    for (int a = 0; a < (int)p.size(); a++)
      for (int b = 0; b < a; b++) {
        if (at(p[a], t) == at(p[b], t))
          return {a, b, t, false};
        if (at(p[a], t - 1) == at(p[b], t) && at(p[b], t - 1) == at(p[a], t))
          return {a, b, t, true};
      }
  return {};
}
struct World {
  int w, n, h = 0;
  vector<Path> adj, dist;
  vector<vector<pair<int, int>>> visits;
  Plan parent;
  vector<vector<short>> occ;
  vector<char> freeAgent;
  vector<unsigned> visited;
  unsigned stamp = 0;
  World(const J &d) {
    auto rows = d["rows"].get<vector<string>>();
    w = rows[0].size();
    n = w * rows.size();
    adj.resize(n);
    for (int x = 0; x < n; x++)
      if (string(".GS").find(rows[x / w][x % w]) != string::npos)
        for (int y : {x - w, x - 1, x + 1, x + w, x})
          if (y >= 0 && y < n && abs(x % w - y % w) <= 1 &&
              string(".GS").find(rows[y / w][y % w]) != string::npos)
            adj[x].push_back(y);
    parent = d["paths"].get<Plan>();
    dist.resize(parent.size());
    freeAgent.resize(parent.size());
    for (auto &r : parent)
      h = max(h, int(r.size()));
    visits.resize(n);
    for (int i = 0; i < (int)parent.size(); i++)
      for (int t = 0; t < (int)parent[i].size(); t++)
        visits[parent[i][t]].emplace_back(i, t);
#ifdef TIME_ASTAR
    visited.resize(min<long long>(12000000, (long long)n * (h + 24)));
#endif
    occ.assign(h, vector<short>(n, -1));
    for (int i = 0; i < (int)parent.size(); i++)
      for (int t = 0; t < h; t++)
        occ[t][at(parent[i], t)] = i;
  }
  int fixed(int x, int t) const {
    int i = occ[min(h - 1, t)][x];
    return (i < 0 || freeAgent[i]) ? -1 : i;
  }
  const Path &distances(int i) {
    auto &d = dist[i];
    if (d.empty()) {
      d.assign(n, INT_MAX);
      int g = parent[i].back();
      d[g] = 0;
      deque<int> q{g};
      while (!q.empty()) {
        int x = q.front();
        q.pop_front();
        for (int y : adj[x])
          if (d[y] == INT_MAX) {
            d[y] = d[x] + 1;
            q.push_back(y);
          }
      }
    }
    return d;
  }
};
struct Repair {
  World &m;
  Path ids;
  int k, old, upper;
  Plan orig, best, pool;
  map<Path, int> index;
  int llcap = 30000, cut = 0, exhaust = 0;
  vector<int> last;
  Repair(World &w, Path g) : m(w), ids(g), k(g.size()) {
    fill(m.freeAgent.begin(), m.freeAgent.end(), 0);
    for (int i : ids) {
      m.freeAgent[i] = 1;
      orig.push_back(m.parent[i]);
    }
    for (int i : ids) {
      int t = m.h - 1;
      while (t >= 0 && m.fixed(m.parent[i].back(), t) < 0)
        t--;
      last.push_back(t);
    }
    old = upper = sumcost(orig);
    best = orig;
  }
#ifndef TIME_ASTAR
#include "sipp.inc"
#else
  struct Node {
    int x, t, prev;
  };
  // Each (cell,time) has just one g. Wait through the last future reservation
  // at goal.
  Path low(int a, const Plan &p, int higher, const vector<Ban> &bs = {},
           int maxcost = INT_MAX) {
    int id = ids[a], s = orig[a].front(), g = orig[a].back();
    const auto &d = m.distances(id);
    int hold = last[a] + 1, stop = m.h - 1;
    for (auto c : bs)
      if (c.i == a)
        stop = max(stop, c.t);
    for (int b = 0; b < k; b++)
      if (higher >> b & 1)
        stop = max(stop, int(p[b].size() - 1));
    for (auto c : bs)
      if (c.i == a && c.v == g && c.u < 0)
        hold = max(hold, c.t + 1);
    for (int b = 0; b < k; b++)
      if (higher >> b & 1) {
        auto &r = p[b];
        for (int t = int(r.size()) - 1; t >= hold; t--)
          if (r[t] == g) {
            hold = t + 1;
            break;
          }
      }
    using Key = array<int, 3>;
    priority_queue<Key, vector<Key>, greater<Key>> open;
    vector<Node> nodes{{s, 0, -1}};
    open.push({d[s], 0, 0});
    unordered_set<long long> seen;
    int pops = 0;
    // Beyond the last dynamic event, earlier arrival at a cell dominates later
    // arrival.
    unordered_set<int> tail;
    if (++m.stamp == 0)
      throw runtime_error("stamp overflow");
    while (!open.empty()) {
      int j = open.top()[2];
      open.pop();
      auto [x, t, prev] = nodes[j];
      if (t >= stop && !tail.insert(x).second)
        continue;
      if (x == g && t >= hold) {
        Path r;
        for (; j >= 0; j = nodes[j].prev)
          r.push_back(nodes[j].x);
        reverse(r.begin(), r.end());
        return r;
      }
      if (++pops > llcap) {
        cut++;
        return {};
      }
      int u = t + 1, other = m.fixed(x, u);
      for (int y : m.adj[x]) {
        if (u + d[y] > maxcost || m.fixed(y, u) >= 0 ||
            (other >= 0 && m.fixed(y, t) == other))
          continue;
        bool ok = true;
        for (int b = 0; b < k; b++)
          if (higher >> b & 1) {
            int v = at(p[b], u);
            if (v == y || (v == x && at(p[b], t) == y)) {
              ok = false;
              break;
            }
          }
        if (!ok)
          continue;
        for (auto c : bs)
          if (c.i == a && c.t == u && c.v == y && (c.u == -1 || c.u == x)) {
            ok = false;
            break;
          }
        if (!ok)
          continue;
        size_t key = (size_t)u * m.n + y;
        if (key < m.visited.size()) {
          if (m.visited[key] == m.stamp)
            continue;
          m.visited[key] = m.stamp;
        } else if (!seen.insert(key).second)
          continue;
        open.push({u + d[y], -u, (int)nodes.size()});
        nodes.push_back({y, u, j});
      }
    }
    exhaust++;
    return {};
  }
#endif
  int put(const Path &r) {
    auto z = index.emplace(r, pool.size());
    if (z.second)
      pool.push_back(r);
    return z.first->second;
  }
  J result(const Plan &p, string status = "ok") {
    Path ref;
    for (auto &r : p)
      ref.push_back(r.empty() ? -1 : put(r));
    J o = {{"status", status}, {"ref", ref}, {"gain", 0}};
    if (status == "ok") {
      if (first(p).a >= 0)
        throw runtime_error("internal clash");
      int cost = sumcost(p);
      o["cost"] = cost;
      o["gain"] = max(0, old - cost);
      if (cost < upper) {
        upper = cost;
        best = p;
      }
    }
    return o;
  }
  // Identical priority prefixes are deterministic, even across independent
  // draws.
  map<Path, Path> memo;
  J pp(Path ord) {
    Plan p(k);
    int mask = 0;
    Path prefix;
    // Each as-yet-unplanned agent must pay at least its free-grid shortest
    // distance.
    int slack = old;
    for (int b = 0; b < k; b++)
      slack -= m.distances(ids[b])[orig[b].front()];
    for (int a : ord) {
      prefix.push_back(a);
      auto it = memo.find(prefix);
      if (it == memo.end()) {
        p[a] =
            low(a, p, mask, {}, slack + m.distances(ids[a])[orig[a].front()]);
        if (p[a].empty())
          return result(p, cut ? "low_cap" : "over_incumbent_or_blocked");
        if (prefix.size() <= 4)
          memo[prefix] = p[a];
      } else
        p[a] = it->second;
      slack -= int(p[a].size()) - 1 - m.distances(ids[a])[orig[a].front()];
      mask |= 1 << a;
    }
    return result(p);
  }
  // A partial order is represented by transitive ancestor bitsets.
  J pbs(const Plan &root, int cap) {
    struct State {
      Plan p;
      Path above;
    };
    vector<State> todo{{root, Path(k)}};
    int expanded = 0, pruned = 0, initial = cut;
    J r;
    while (!todo.empty() && expanded < cap) {
      auto [p, before] = move(todo.back());
      todo.pop_back();
      auto c = first(p);
      if (c.a < 0) {
        r = result(p);
        break;
      }
      expanded++;
      vector<State> children;
      for (int lo : {c.a, c.b}) {
        int hi = c.a + c.b - lo;
        if (before[hi] >> lo & 1)
          continue;
        auto next = before;
        for (int i = 0; i < k; i++)
          if (i == lo || (before[i] >> lo & 1))
            next[i] |= before[hi] | (1 << hi);
        Plan q = p;
        Path order(k);
        iota(order.begin(), order.end(), 0);
        stable_sort(order.begin(), order.end(), [&](int x, int y) {
          return __builtin_popcount(next[x]) < __builtin_popcount(next[y]);
        });
        bool ok = true;
        for (int i : order)
          if (i == lo || (next[i] >> lo & 1)) {
            // Replan all affected agents in topological order.
            q[i] = low(i, q, next[i]);
            if (q[i].empty()) {
              ok = false;
              pruned++;
              break;
            }
          }
        if (ok)
          children.push_back({move(q), move(next)});
      }
      if (children.size() == 2 &&
          sumcost(children[0].p) < sumcost(children[1].p))
        swap(children[0], children[1]);
      for (auto &z : children)
        todo.push_back(move(z));
    }
    if (r.is_null())
      r = result({}, !todo.empty()   ? "pbs_cap"
                     : cut > initial ? "low_cap"
                                     : "order_tree_exhausted");
    r["expanded"] = expanded;
    r["cut"] = cut - initial;
    r["pruned"] = pruned;
    return r;
  }
  J cbs(Plan root, int cap) {
    struct State {
      int cost, id;
      Plan p;
      vector<Ban> bs;
    };
    auto cmp = [](const State &a, const State &b) {
      return tie(a.cost, a.id) > tie(b.cost, b.id);
    };
    priority_queue<State, vector<State>, decltype(cmp)> q(cmp);
    int id = 0, expanded = 0, low_start = cut, lb = sumcost(root), root_lb = lb;
    q.push({lb, id, root, {}});
    // 'upper' always has a witness, including the unchanged incumbent.
    while (!q.empty() && q.top().cost < upper && expanded < cap) {
      auto s = q.top();
      q.pop();
      lb = s.cost;
      auto c = first(s.p);
      if (c.a < 0) {
        best = s.p;
        upper = s.cost;
        break;
      }
      expanded++;
      for (int i : {c.a, c.b}) {
        auto bs = s.bs;
        bs.push_back(
            {i, c.t, c.edge ? at(s.p[i], c.t - 1) : -1, at(s.p[i], c.t)});
        auto r =
            low(i, s.p, 0, bs, upper - 1 - s.cost + int(s.p[i].size()) - 1);
        if (cut != low_start)
          break; // cannot discard a branch on incomplete low-level work
        if (r.empty())
          continue;
        Plan p = s.p;
        p[i] = move(r);
        int d = sumcost(p);
        if (d < s.cost)
          throw runtime_error("non-monotone");
        if (d < upper)
          q.push({d, ++id, move(p), move(bs)});
      }
      if (cut != low_start)
        break;
    }
    if (cut == low_start)
      lb = q.empty() ? upper : min(upper, q.top().cost);
    J r = result(best);
    r["root_lb"] = root_lb;
    r["expanded"] = expanded;
    r["generated"] = id + 1;
    r["status"] = lb == upper        ? "optimal"
                  : cut != low_start ? "low_cap"
                                     : "cbs_cap";
    r["lb"] = lb;
    r["ub"] = upper;
    return r;
  }
  J run(const J &job) {
    J o;
    o["old"] = old;
    if (job.contains("low_limit"))
      llcap = job["low_limit"];
#ifndef TIME_ASTAR
    independent.resize(k);
    for (int i = 0; i < k; i++)
      independent[i] = low(i, independent, 0);
#endif
    for (auto &ord : job.at("orders")) {
      cut = 0;
      auto p = ord.get<Path>();
      auto r = pp(p);
      r["order"] = p;
      o["pp"].push_back(r);
    }
    cut = 0;
    Plan root(k);
    int lb = 0;
    for (int a = 0; a < k; a++) {
#ifdef TIME_ASTAR
      root[a] = low(a, root, 0);
#else
      root[a] = independent[a];
#endif
      lb += root[a].empty() ? m.distances(ids[a])[orig[a].front()]
                            : int(root[a].size()) - 1;
    }
    if (cut || count(root.begin(), root.end(), Path{})) {
      o["pbs"] = result({}, "root_incomplete");
      J c = result(best);
      c["lb"] = lb;
      c["ub"] = upper;
      c["status"] = "root_incomplete";
      o["cbs"] = c;
    } else {
      o["pbs"] = pbs(root, job.at("pbs_limit"));
      o["cbs"] = cbs(root, job.at("cbs_limit"));
    }
    o["paths"] = pool;
    return o;
  }
};
int main() {
  ios::sync_with_stdio(false);
  J d;
  cin >> d;
  World m(d);
  J out = J::array();
  for (auto &job : d.at("jobs")) {
    Repair r(m, job.at("g").get<Path>());
    out.push_back(r.run(job));
  }
  cout << out << '\n';
}
