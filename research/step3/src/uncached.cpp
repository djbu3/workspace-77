// Fresh A* per priority, and fresh original SIPP without PP prefix memoization.
#define INDEPENDENT_PP
#include "certify.cpp"
#include "step2_low.hpp"
int main() {
  J doc;
  cin >> doc;
  Grid a(doc);
  World b(doc);
  P g = doc["g"].get<P>();
  for (int id : g)
    a.freeIDs[id] = 1;
  J out;
  map<P, int> stored;
  auto save = [&](const P &p) {
    auto e = stored.emplace(p, stored.size());
    if (e.second)
      out["paths"].push_back(p);
    return e.first->second;
  };
  for (auto &item : doc["orders"]) {
    P order = item.get<P>();
    P idx(g.size(), -1), alt = idx;
    Plan priors;
    for (int j : order) {
      int h = a.h;
      for (auto &p : priors)
        h = max(h, cost(p));
      P r = a.single(g[j], a.n + h, priors);
      if (r.empty())
        break;
      idx[j] = save(r);
      priors.push_back(r);
    }
    // A fresh Repair has neither memoized prefixes nor independent paths.
    // Recreate the original solo-path preference for each order.
    Repair s(b, g);
    s.llcap = INT_MAX;
    s.independent.resize(g.size());
    for (int j : order)
      s.independent[j] = s.low(j, s.independent, 0);
    Plan solution(g.size());
    int mask = 0;
    for (int j : order) {
      solution[j] = s.low(j, solution, mask);
      require(!s.cut);
      if (solution[j].empty())
        break;
      alt[j] = save(solution[j]);
      mask |= 1 << j;
    }
    out["astar"].push_back(idx);
    out["sipp"].push_back(alt);
  }
  cout << out << '\n';
}
