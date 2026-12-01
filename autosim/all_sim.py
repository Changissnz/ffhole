from .fc_sim import * 
from .fe_sim import * 
from .fi_sim import * 
import time 

def run_solution_searcher(S):
    assert type(S) == SimulationSolutionSearch

    t = time.time() 
    while not S.fin_stat: 
        t2 = time.time() 
        S.process_one()
        print("-- timenga: ",time.time() - t2)

    Q = [q[2] for q in S.results]
    print("\n\nSCORES")
    for (i,q) in enumerate(Q): 
        print("PRNG #{} --> {}".format(i,q)) 
    return S.results,S.best 