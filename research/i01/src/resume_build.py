"""Instrument the native TACKLE LNS engine for paired continuations from arbitrary incumbents."""

import os, subprocess as sp
from pathlib import Path

W = Path(os.environ["W"])
src = W / "upstream/counterfactual-mapf-lns"
s = (src / "src/LNS.cpp").read_text()


def inject(target, insert):
    global s
    assert s.count(target) == 1
    s = s.replace(target, insert)


inject(
    "bool LNS::getInitialSolution()\n{",
    """bool LNS::getInitialSolution()
{
    if(std::getenv("RESUME")){
        std::ifstream f("start");
        initial_sum_of_costs=0;
        for(auto& a:agents){
            int n,x;
            if(!(f>>n)||n<1) throw std::runtime_error("bad input");
            a.path.clear();
            while(n--){ f>>x; a.path.emplace_back(x); }
            initial_sum_of_costs+=a.path.size()-1;
            path_table.insertPath(a.id,a.path);
        }
        sum_of_costs=initial_sum_of_costs;
        neighbor.sum_of_costs=sum_of_costs;
        return true;
    }""",
)
inject(
    "        if (ALNS)\n        {\n            chooseDestroyHeuristicbyALNS();",
    """        if(std::getenv("TAPE")){
            static std::ifstream fixed("tape");
            int n;
            if(!(fixed>>n))throw std::runtime_error("short tape");
            neighbor.agents.resize(n);
            for(int& x:neighbor.agents)fixed>>x;
            succ=true;
        }else{
        if (ALNS)
        {
            chooseDestroyHeuristicbyALNS();""",
)
inject(
    "        searchSuccess = succ? 1 : 0;",
    """        }
        searchSuccess = succ? 1 : 0;""",
)
inject(
    "    auto shuffled_agents = neighbor.agents;\n    std::random_shuffle(shuffled_agents.begin(), shuffled_agents.end());\n    if (screen >= 2) {",
    """    auto shuffled_agents = neighbor.agents;
    if(!std::getenv("TAPE"))std::random_shuffle(shuffled_agents.begin(),shuffled_agents.end());
    cout<<"ORDER";
    for(int i:shuffled_agents)cout<<" "<<i;
    cout<<endl;
    if (screen >= 2) {""",
)
inject(
    "        sum_of_costs += neighbor.sum_of_costs - neighbor.old_sum_of_costs;",
    """        sum_of_costs += neighbor.sum_of_costs - neighbor.old_sum_of_costs;
        cout<<"SOC "<<sum_of_costs<<" "<<succ<<endl;
        if(succ)for(int i:neighbor.agents){
            cout<<"ROUTE "<<i;
            for(auto& e:agents[i].path)cout<<" "<<e.location;
            cout<<endl;
        }""",
)
(W / "resume.cpp").write_text(s)
obj = sorted(p for p in (W / "build-tackle").glob("*.o") if p.name != "src_LNS.cpp.o")
sp.run(
    [
        os.environ["CXX"],
        "--sysroot=" + os.environ["D"],
        "-std=c++14",
        "-DNDEBUG",
        "-O2",
        "-w",
        "-Iinc",
        "-Iinc/PIBT",
        "-Iinc/CBS",
        "-I" + str(W / "deps/usr/include/eigen3"),
        "-include",
        "bits/stdc++.h",
        W / "resume.cpp",
        *obj,
        "-lboost_program_options",
        "-lboost_filesystem",
        "-lpthread",
        "-o",
        W / "resume",
    ],
    check=True,
    cwd=src,
)
