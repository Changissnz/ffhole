from automatons.false_incompetency import * 
from xFS_bots.graph_problems.sim_solution_search import * 

def FI_prng_assignment_function_(agent_idn:str): 
    
    def f(fi_bot,prg):
        assert type(fi_bot) == FalseIncompetency
        fi_bot.set_prg(agent_idn,prg)
        return 

    return f 

def FI_env_mode_shift_function(fi_bot): 
    return None 

def FI_env_solution_fetch(fi_bot): 
    return fi_bot.score() 

def FI_env_cmp_solution_(agent_idn:str): 
    assert agent_idn in {"demander","executives"}

    def f(fi_bot,fi_bot2): 
        s1 = FI_env_solution_fetch(fi_bot)
        s2 = FI_env_solution_fetch(fi_bot2)

        if agent_idn == "demander": 
            return s1 > s2 
        return s1 < s2  

    return f 

def FI_env_run(fi_bot:FalseIncompetency):

    while not fi_bot.fin_stat: 
        next(fi_bot)    
    return

"""
main method
""" 
def solution_searcher_for_FI(fi,prng_seq,agent_idn:str):
    assert type(fi) == FalseIncompetency
    assert agent_idn in {"demander","executives"}

    FI_prng_assignment = FI_prng_assignment_function_(agent_idn)
    FI_env_cmp_solution = FI_env_cmp_solution_(agent_idn)

    return SimulationSolutionSearch(fi,FI_env_run,prng_seq,\
        FI_prng_assignment,FI_env_mode_shift_function,\
        FI_env_solution_fetch,FI_env_cmp_solution,verbose=True) 