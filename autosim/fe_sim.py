from automatons.false_entry import * 
from xFS_bots.graph_problems.sim_solution_search import * 

def FE_prng_assignment_function_(agent_idn:str): 
    
    def f(fe_bot,prg):
        assert type(fe_bot) == FalseEntry 
        fe_bot.set_prg(agent_idn,prg)
        return 

    return f 

def FE_env_mode_shift_function(fe_bot): 
    return None 

def FE_env_solution_fetch_function_(agent_idn:str): 
    assert agent_idn in {"surface","swarm"}
    
    def f(fe_bot): 
        x = fe_bot.score() 
        return x[0] if agent_idn == "swarm" else x[1] 
    
    return f

def FE_env_cmp_solution_(agent_idn:str): 

    def f(fe_bot,fe_bot2): 
        s1 = FE_env_solution_fetch_function_(agent_idn)(fe_bot)
        s2 = FE_env_solution_fetch_function_(agent_idn)(fe_bot2)
        return s1 > s2

    return f 

def FE_env_run(fe_bot:FalseEntry):
    while not fe_bot.fin_stat:
        next(fe_bot)
    return

"""
main method
""" 
def solution_searcher_for_FE(fe,prng_seq,agent_idn:str):
    assert type(fe) == FalseEntry  
    assert agent_idn in {"surface","swarm"}

    FE_prng_assignment = FE_prng_assignment_function_(agent_idn)
    FE_env_solution_fetch = FE_env_solution_fetch_function_(agent_idn)
    FE_env_cmp_solution = FE_env_cmp_solution_(agent_idn)

    return SimulationSolutionSearch(fe,FE_env_run,prng_seq,\
        FE_prng_assignment,FE_env_mode_shift_function,\
        FE_env_solution_fetch,FE_env_cmp_solution,verbose=True) 
