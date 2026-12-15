from automatons.false_claim_i import * 
from automatons.false_claim_ar import * 
from automatons.false_claim_s import * 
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
    assert type(fc) in {FalseClaimTypeI,FalseClaimTypeAR}  
    assert num_iter > 0 
    assert agent_idn in {"claimant","subject"} 

    FC_env_run = FC_env_run_(num_iter) 
    FC_prng_assignment = FC_prng_assignment_function_(agent_idn)
    FC_env_solution_fetch = FC_env_solution_fetch_function_(agent_idn)
    FC_env_cmp_solution = FC_env_cmp_solution_(agent_idn)

    return SimulationSolutionSearch(fc,FC_env_run,prng_seq,\
        FC_prng_assignment,FC_env_mode_shift_function,\
        FC_env_solution_fetch,FC_env_cmp_solution,verbose=True) 

#---------------- for False Claim Type S 

def FCS_prng_assignment(fc_bot,prg): 
    assert type(fc_bot) == FalseClaimTypeS

    fc_bot.set_prg(prg)
    return 

def FCS_env_solution_fetch_function_(score_type:str): 
    assert score_type in {"inaccuracy","false neg"} 

    def f(fc_bot):
        assert type(fc_bot) == FalseClaimTypeS

        q = fc_bot.score()

        if score_type == "inaccuracy": 
            return round(zero_div(q[0][0],q[0][1],0.0),5)
        return q[2] - q[1]

    return f 

def FCS_env_cmp_solution_(score_type:str): 

    def f(fc_bot,fc_bot2): 
        assert type(fc_bot) == FalseClaimTypeS == type(fc_bot2)

        s1 = FCS_env_solution_fetch_function_(score_type)(fc_bot)
        s2 = FCS_env_solution_fetch_function_(score_type)(fc_bot2) 

        if score_type == "inaccuracy": 
            return s1 < s2
        else: 
            return s1 > s2 
    return f 

"""
main method
""" 
def solution_searcher_for_FCS(fc,prng_seq,num_iter:int,score_type:str):
    assert type(fc) == FalseClaimTypeS
    assert num_iter > 0 

    FCS_env_run = FC_env_run_(num_iter) 
    FCS_env_solution_fetch = FCS_env_solution_fetch_function_(score_type)
    FCS_env_cmp_solution = FCS_env_cmp_solution_(score_type)

    return SimulationSolutionSearch(fc,FCS_env_run,prng_seq,\
        FCS_prng_assignment,FC_env_mode_shift_function,\
        FCS_env_solution_fetch,FCS_env_cmp_solution,verbose=True) 