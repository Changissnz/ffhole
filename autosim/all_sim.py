from .fc_sim import * 
from .fe_sim import * 
from .fi_sim import * 
from .fq_sim import * 
import time 

def run_solution_searcher(S):
    assert type(S) == SimulationSolutionSearch

    t = time.time() 
    durations = [] 
    while not S.fin_stat: 
        t2 = time.time() 
        S.process_one()
        d = time.time() - t2
        durations.append(d) 
        print("-- timenga: ",d)
    durations.pop(-1)
    print("\n\naverage duration: ",np.mean(durations))

    Q = [q[2] for q in S.results]
    print("\n\nSCORES")
    for (i,q) in enumerate(Q): 
        print("PRNG #{} --> {},duration --> {}".format(i,q,durations[i]))  

    print("\tBEST: ",S.best[-1])
    return S.results,S.best,durations