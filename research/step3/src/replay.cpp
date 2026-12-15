// Use the frozen SIPP implementation for a controlled intervention on cost
// cutoff and neighbor iteration only. No PP gains, statuses or orders are read
// here.
#include "step2_low.hpp"

struct Driver : Repair {
  map<Path, int> calls;
  Driver(World &w, const Path &g) : Repair(w, g) {
    llcap = INT_MAX;
    independent.resize(k);
    for (int i = 0; i < k; i++) {
      independent[i] = low(i, independent, 0);
      if (independent[i].empty())
        throw logic_error("incumbent proves solo feasibility");
    }
  }
  // The low-level problem is determined by agent and assigned routes,
  // regardless of the historical order in which those routes were chosen.
  int plan(int a, Path &refs) {
    refs[a] = -2;
    auto it = calls.find(refs);
    if (it != calls.end())
      return refs[a] = it->second;
    Plan routes(k);
    int mask = 0;
    for (int i = 0; i < k; i++)
      if (refs[i] >= 0) {
        routes[i] = pool.at(refs[i]);
        mask |= 1 << i;
      }
    Path r = low(a, routes, mask);
    if (cut)
      throw runtime_error("search guard");
    int id = r.empty() ? -1 : put(r);
    calls.emplace(refs, id);
    return refs[a] = id;
  }
  J enumerate(const J &job) {
    J rows = J::array();
    map<Path, int> patterns;
    Path seq;
    bool pack = job.value("pack", false);
    auto visit = [&](const Path &order) {
      Path refs(k, -1);
      for (int a : order)
        if (plan(a, refs) < 0)
          break;
      if (pack) {
        auto e = patterns.emplace(refs, patterns.size());
        if (e.second)
          rows.push_back(refs);
        seq.push_back(e.first->second);
      } else
        rows.push_back(refs);
    };
    if (job.contains("orders")) {
      for (auto &o : job["orders"])
        visit(o.get<Path>());
    } else {
      Path order(k);
      iota(order.begin(), order.end(), 0);
      do
        visit(order);
      while (next_permutation(order.begin(), order.end()));
    }
    J result = {
        {"g", ids}, {"old", old}, {"paths", pool}, {"calls", calls.size()}};
    result["refs"] = move(rows);
    if (pack)
      result["seq"] = seq;
    return result;
  }
};

int main() {
  ios::sync_with_stdio(false);
  J d;
  cin >> d;
  World w(d);
  auto adj = w.adj;
  // Relative search order U,L,R,D transformed by each grid symmetry.
  for (const J &job : d["jobs"]) {
    int s = job.value("tie", 0);
    if (s < 0 || s >= 8)
      throw invalid_argument("tie");
    int v = (s & 4) ? 1 : w.w, h = (s & 4) ? w.w : 1;
    if (s & 2)
      v = -v;
    if (s & 1)
      h = -h;
    for (int x = 0; x < w.n; x++) {
      w.adj[x].clear();
      for (int y : {x - v, x - h, x + h, x + v, x}) {
        if (find(adj[x].begin(), adj[x].end(), y) != adj[x].end())
          w.adj[x].push_back(y);
      }
    }
    Driver r(w, job["g"].get<Path>());
    if (job.value("pbs", false)) {
      J res = r.pbs(r.independent, 256);
      res["paths"] = r.pool;
      res["g"] = r.ids;
      cout << res << "\n";
      continue;
    }
    cout << r.enumerate(job) << "\n";
  }
}
