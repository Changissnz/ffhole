from automatons.false_claim_i import * 
from automatons.false_claim_ar import * 
from xFS_bots.graph_problems.sim_solution_search import * 

def FC_prng_assignment_function_(agent_idn:str): 
    
    def f(fc_bot,prg):
        assert type(fc_bot) in {FalseClaimTypeI,FalseClaimTypeAR} 
        fc_bot.set_prg(agent_idn,prg)
        return 

    return f 

def FC_env_mode_shift_function(fc_bot): 
    return None 

def FC_env_solution_fetch_function_(agent_idn:str): 
    assert agent_idn in {"subject","claimant"}
    
    def f(fc_bot): 
        if agent_idn == "subject": 
            return fc_bot.subject.cumulative_instability
        return fc_bot.claimant.cumulative_instability
    
    return f

def FC_env_cmp_solution_(agent_idn:str): 

    def f(fc_bot,fc_bot2): 
        s1 = FC_env_solution_fetch_function_(agent_idn)(fc_bot)
        s2 = FC_env_solution_fetch_function_(agent_idn)(fc_bot2)
        return s1 < s2

    return f 

def FC_env_run_(num_iter):

    def f(fc_bot):
        for _ in range(num_iter): 
            next(fc_bot) 
    
    return f 

"""
main method
""" 
def solution_searcher_for_FC(fc,prng_seq,num_iter:int,agent_idn:str):
    assert fc in {FalseClaimTypeI,FalseClaimTypeAR}  
    assert num_iter > 0 
    assert agent_idn in {"claimant","subject"} 

    FC_env_run = FC_env_run_(num_iter) 
    FC_prng_assignment = FC_prng_assignment_function_(agent_idn)
    FC_env_solution_fetch = FC_env_solution_fetch_function_(agent_idn)
    FC_env_cmp_solution = FC_env_cmp_solution_(agent_idn)

    return SimulationSolutionSearch(F,FC_env_run,prng_seq,\
        FC_prng_assignment,FC_env_mode_shift_function,\
        FC_env_solution_fetch,FC_env_cmp_solution,verbose=True) 