// A separate decision check for every archived lower bound. Use the original path ties only to suggest splits.
// Space-time A* with explicit waits, followed by a depth-first bounded CBS
// proof.
#include <bits/stdc++.h>
#include <nlohmann/json.hpp>
#ifndef INDEPENDENT_PP
// Original path ties supply short proof trees. Every bound is recomputed
// independently. No archived CBS open list or decision is trusted.
#include "step2_low.hpp"
#endif
using namespace std;
using J = nlohmann::json;
using P = vector<int>;
using Plan = vector<P>;
int pos(const P &p, int t) { return p[min(t, (int)p.size() - 1)]; }
int cost(const P &p) { return p.size() - 1; }
int sum(const Plan &v) {
  int z = 0;
  for (auto &p : v)
    z += cost(p);
  return z;
}
void require(bool b) {
  if (!b)
    throw runtime_error("inconsistent certificate or collision");
}
struct Restriction {
  int t, x, y;
};
struct Grid {
  int w, n, h = 0, nodes = 0;
  vector<string> rows;
  Plan orig, adj, occ, dist;
  P freeIDs;
  vector<vector<Restriction>> bans;
  Grid(const J &d) {
    rows = d.at("rows").get<vector<string>>();
    w = rows.front().size();
    n = w * rows.size();
    adj.resize(n);
    for (int i = 0; i < n; i++)
      if (open(i))
        for (int j : {i, i + w, i - 1, i + 1, i - w})
          if (open(j) && abs(i % w - j % w) + abs(i / w - j / w) <= 1)
            adj[i].push_back(j);
    orig = d.at("paths").get<Plan>();
    for (auto &p : orig)
      h = max(h, cost(p));
    int r = orig.size();
    dist.resize(r);
    freeIDs.resize(r);
    bans.resize(r);
    occ.assign(h + 1, P(n, -1));
    for (int i = 0; i < r; i++) {
      auto &p = orig[i];
      valid(i, p);
      for (int t = 0; t <= h; t++)
        occ[t][pos(p, t)] = i;
    }
  }
  bool open(int x) {
    return 0 <= x && x < n &&
           string(".GS").find(rows[x / w][x % w]) != string::npos;
  }
  int owner(int x, int t) {
    int id = occ[min(t, h)][x];
    return id < 0 || freeIDs[id] ? -1 : id;
  }
  bool safe(int a, int b, int t) {
    if (owner(b, t) != -1)
      return false;
    if (t > 0 && a != b) {
      int v = owner(b, t - 1);
      if (v >= 0 && owner(a, t) == v)
        return false;
    }
    return true;
  }
  void valid(int id, const P &p) {
    require(p.size() && p.front() == orig[id].front() &&
            p.back() == orig[id].back());
    require(p.size() == 1 || p.back() != p[p.size() - 2]);
    for (int t = 0; t <= max(h, cost(p)); t++) {
      int x = pos(p, max(0, t - 1)), y = pos(p, t);
      require(open(y) && abs(x % w - y % w) + abs(x / w - y / w) <= 1 &&
              safe(x, y, t));
    }
  }
  P &metric(int i) {
    P &d = dist[i];
    if (!d.empty())
      return d;
    int goal = orig[i].back();
    d.assign(n, n + 1);
    d[goal] = 0;
    P q{goal};
    for (size_t j = 0; j < q.size(); j++) {
      int x = q[j];
      for (int v : adj[x])
        if (d[v] > d[x] + 1) {
          d[v] = d[x] + 1;
          q.push_back(v);
        }
    }
    return d;
  }
  P single(int i, int cap, const Plan &prior = {}) {
    int s = orig[i].front(), g = orig[i].back(), last = -1;
    auto &d = metric(i);
    if (d[s] > cap)
      return {};
    for (int j = h; j >= 0; j--)
      if (owner(g, j) >= 0) {
        last = j;
        break;
      }
    for (auto b : bans[i])
      if (b.y == g && b.x < 0)
        last = max(last, b.t);
    int stop = h;
    for (auto &p : prior) {
      stop = max(stop, cost(p));
      for (int t = cost(p); t >= 0; t--)
        if (p[t] == g) {
          last = max(last, t);
          break;
        }
    }
    if (last >= cap)
      return {};
    // Search individual time layers. All paths to a (cell,time) have equal
    // cost.
    struct Node {
      int x, t, parent;
    };
    vector<Node> seen{{s, 0, -1}};
    unordered_set<long long> keys;
    unordered_map<int, int> tail;
    priority_queue<array<int, 3>> todo;
    todo.push({-d[s], 0, 0});
    while (!todo.empty()) {
      int j = todo.top()[2];
      todo.pop();
      auto [x, t, parent] = seen[j];
      if (x == g && t > last) {
        P route(t + 1);
        for (; j != -1; j = seen[j].parent)
          route[seen[j].t] = seen[j].x;
        return route;
      }
      int u = t + 1;
      for (int y : adj[x]) {
        if (u + d[y] > cap || !safe(x, y, u))
          continue;
        bool legal = true;
        for (auto b : bans[i])
          if (b.t == u && b.y == y && (b.x == -1 || b.x == x)) {
            legal = false;
            break;
          }
        for (auto &p : prior)
          if (pos(p, u) == y || (pos(p, t) == y && pos(p, u) == x)) {
            legal = false;
            break;
          }
        int layer = u;
        if (legal && !prior.empty() && u >= stop) {
          if (tail.count(y) && tail[y] <= u)
            continue;
          tail[y] = u;
        }
        if (legal && keys.insert((long long)layer * n + y).second) {
          todo.push({-u - d[y], u, (int)seen.size()});
          seen.push_back({y, u, j});
        }
      }
    }
    return {};
  }
  // 1 = subtree excludes all plans strictly cheaper than bound.
  // 0 = resource guard reached, -1 = cheaper feasible solution discovered.
#ifndef INDEPENDENT_PP
  Repair *hint = nullptr;
  map<P, P> computed;
  P advised(int i, int cap) {
    P optimum = single(i, cap);
    int j = find(hint->ids.begin(), hint->ids.end(), i) - hint->ids.begin();
    vector<Ban> bs;
    for (auto b : bans[i])
      bs.push_back({j, b.t, b.x, b.y});
    P path = hint->low(j, {}, 0, bs, cap);
    require(!hint->cut && path.size() == optimum.size());
    return path;
  }
  P again(int i, int cap) {
    P key{i, cap};
    for (auto b : bans[i])
      key.insert(key.end(), {b.t, b.x, b.y});
    auto it = computed.find(key);
    if (it == computed.end())
      it = computed.emplace(key, advised(i, cap)).first;
    return it->second;
  }
  int prove(const P &ids, Plan &plan, int bound) {
    int s = sum(plan);
    if (s >= bound)
      return 1;
    if (nodes >= 1500)
      return 0;
    int k = ids.size(), end = 0;
    for (auto &p : plan)
      end = max(end, cost(p));
    for (int t = 1; t <= end; t++)
      for (int b = 1; b < k; b++)
        for (int a = 0; a < b; a++) {
          int u = pos(plan[a], t), v = pos(plan[b], t);
          if (u != v && (pos(plan[a], t - 1) != v || pos(plan[b], t - 1) != u))
            continue;
          nodes++;
          for (int j : {a, b}) {
            int i = ids[j];
            bans[i].push_back(
                {t, u == v ? -1 : pos(plan[j], t - 1), pos(plan[j], t)});
            P r = again(i, bound - 1 - s + cost(plan[j]));
            int decision = 1;
            if (!r.empty()) {
              require(cost(r) >= cost(plan[j]));
              r.swap(plan[j]);
              decision = prove(ids, plan, bound);
              r.swap(plan[j]);
            }
            bans[i].pop_back();
            if (decision != 1)
              return decision;
          }
          return 1;
        }
    return -1;
  }
  J audit(const J &x, World &w) {
    auto ids = x["g"].get<P>();
    Repair solver(w, ids);
    solver.llcap = INT_MAX;
    hint = &solver;
    int k = ids.size(), old = 0;
    fill(freeIDs.begin(), freeIDs.end(), 0);
    Plan root;
    for (int i : ids) {
      old += cost(orig[i]);
      freeIDs[i] = 1;
    }
    require(x["old"] == old);
    if (!x.value("paths_only", false))
      for (int i : ids) {
        P p = advised(i, cost(orig[i]));
        require(!p.empty());
        root.push_back(p);
      }
    // Verify new routes against the complement, every used pair against
    // one another, with an explicit cache for repeated path pairs.
    Plan pool = x["paths"].get<Plan>();
    vector<int> agent(pool.size(), -1);
    set<pair<int, int>> combos;
    for (auto &row : x.at("refs")) {
      P refs = row.get<P>();
      require(refs.size() == ids.size());
      for (int a = 0; a < k; a++)
        if (refs[a] != -1) {
          int j = refs[a];
          if (agent.at(j) < 0) {
            valid(ids[a], pool[j]);
            agent[j] = a;
          }
          require(agent[j] == a);
          for (int b = 0; b < a; b++)
            if (refs[b] >= 0 && combos.emplace(j, refs[b]).second) {
              auto &p = pool[j];
              auto &q = pool[refs[b]];
              for (int t = 0; t <= max(cost(p), cost(q)); t++) {
                require(pos(p, t) != pos(q, t));
                if (t)
                  require(pos(p, t - 1) != pos(q, t) ||
                          pos(p, t) != pos(q, t - 1));
              }
            }
        }
    }
    if (x.value("paths_only", false))
      return {
          {"paths", int(agent.size()) - count(agent.begin(), agent.end(), -1)},
          {"pairs", combos.size()}};
    nodes = 0;
    computed.clear();
    int bound = x["lb"];
    require(bound >= sum(root) && sum(root) == x["root"]);
    int decision = prove(ids, root, bound);
    if (decision < 0)
      throw runtime_error("counterexample to lower bound");
    return {
        {"checked", decision},
        {"nodes", nodes},
        {"root", sum(root)},
        {"dist", metric(ids[0])[orig[ids[0]][0]]},
        {"pairs", combos.size()},
        {"paths", int(agent.size()) - count(agent.begin(), agent.end(), -1)}};
  }
#endif
};
#ifndef INDEPENDENT_PP
int main() {
  J doc;
  cin >> doc;
  Grid grid(doc);
  World w(doc);
  J res;
  for (auto &x : doc["groups"])
    res["checks"].push_back(grid.audit(x, w));
  P d;
  if (!doc.value("paths_only", false))
    for (int i = 0; i < int(grid.orig.size()); i++)
      d.push_back(grid.metric(i)[grid.orig[i].front()]);
  res["shortest"] = d;
  cout << res << '\n';
}

#endif
