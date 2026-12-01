from automatons.false_question_dd import * 
from automatons.false_question_sp import * 
from xFS_bots.graph_problems.sim_solution_search import * 

def FQDD_prng_assignment_function_(agent_idn:str): 
    
    def f(fq_bot,prg):
        assert type(fq_bot) == FalseQuestionTypeDD
        fq_bot.set_prg(agent_idn,prg)
        return 

    return f 

def FQDD_env_mode_shift_function(fq_bot): 
    return None 

def FQDD_env_solution_fetch_function_(agent_idn:str,swarm_score_type=None): 
    assert agent_idn in {"subject","swarm"}
    
    if agent_idn == "swarm": 
        assert swarm_score_type in {"autocorrect","inconsistency"}
    else: 
        assert type(swarm_score_type) == type(None) 

    def f(fq_bot): 
        if agent_idn == "subject": 
            return fq_bot.cumulative_path_score

        if swarm_score_type == "autocorrect": 
            return sum(fq_bot.cumulative_inconsistencies_S.values()) 
        
        x = sum(fq_bot.cumulative_errors.values()) - \
            fq_bot.cumulative_errors["subject"]
        return round(x,5) 

    return f 

def FQDD_env_cmp_solution_function_(agent_idn:str,swarm_score_type=None): 
    assert agent_idn in {"subject","swarm"}

    if agent_idn == "swarm": 
        assert swarm_score_type in {"autocorrect","inconsistency"}
    else: 
        assert type(swarm_score_type) == type(None) 

    def f(fq_bot,fq_bot2): 
        s1 = FQDD_env_solution_fetch_function_(agent_idn,swarm_score_type)(fq_bot)
        s2 = FQDD_env_solution_fetch_function_(agent_idn,swarm_score_type)(fq_bot2)
        return s1 < s2 

    return f 

def FQDD_env_run_function_(num_iter:int): 
    assert num_iter > 0 and type(num_iter) == int 

    def f(fq_bot:FalseQuestionTypeDD):
        for _ in range(num_iter):  
            fq_bot.exec_one_objective()

    return f

"""
main method
""" 
def solution_searcher_for_FQDD(fq,prng_seq,num_iter:int,agent_idn:str,swarm_score_type:str):
    assert type(fq) == FalseQuestionTypeDD
    assert agent_idn in {"subject","swarm"}

    FQDD_env_run = FQDD_env_run_function_(num_iter)
    FQDD_prng_assignment = FQDD_prng_assignment_function_(agent_idn)
    FQDD_env_cmp_solution = FQDD_env_cmp_solution_function_(agent_idn,swarm_score_type)
    FQDD_env_solution_fetch = FQDD_env_solution_fetch_function_(agent_idn,swarm_score_type)
    FQDD_env_cmp_solution = FQDD_env_cmp_solution_function_(agent_idn,swarm_score_type)

    return SimulationSolutionSearch(fq,FQDD_env_run,prng_seq,\
        FQDD_prng_assignment,FQDD_env_mode_shift_function,\
        FQDD_env_solution_fetch,FQDD_env_cmp_solution,verbose=True) 

#---------------------------------------------------------------------------------------------
#---------------------------------------------------------------------------------------------


def FQSP_prng_assignment_function_(agent_idn:str): 
    assert agent_idn in {"subject","questioner"}

    def f(fq_bot,prg):
        assert type(fq_bot) == FalseQuestionTypeSP
        fq_bot.set_prg(prg,is_subject=agent_idn == "subject")
        return 

    return f 

def FQSP_env_mode_shift_function(fq_bot): 
    return None 

def FQSP_env_solution_fetch_function_(agent_idn:str,obj_type): 
    assert agent_idn in {"subject","questioner"} 
    assert obj_type in {1,2,3}

    def f(fq_bot): 
        assert type(fq_bot) == FalseQuestionTypeSP

        if obj_type == 1: 
            x = fq_bot.obj_1_score(full_output=True) 
            return len(x[0])
        elif obj_type == 2: 
            x = fq_bot.obj_2_score() 
            return x[0] / x[1] / x[2] 
        
        x0 = fq_bot.obj_1_score(full_output=True) 
        y0 = len(x0[0])

        x1 = fq_bot.obj_2_score() 
        y1 = x1[0]

        return y0 + y1 

    return f 

def FQSP_env_cmp_solution_function_(agent_idn:str,obj_type): 
    assert agent_idn in {"subject","questioner"} 
    assert obj_type in {1,2,3}

    def f(fq_bot,fq_bot2): 
        assert type(fq_bot) == FalseQuestionTypeSP
        assert type(fq_bot2) == FalseQuestionTypeSP

        s1 = FQSP_env_solution_fetch_function_(agent_idn,obj_type)(fq_bot)
        s2 = FQSP_env_solution_fetch_function_(agent_idn,obj_type)(fq_bot2)

        if agent_idn == "questioner": 
            return s1 > s2 
        return s1 < s2 

    return f 

def FQSP_env_run(fq_bot:FalseQuestionTypeSP):
    assert type(fq_bot) == FalseQuestionTypeSP

    while not fq_bot.fin_stat: 
        next(fq_bot)
    return

"""
main method
""" 
def solution_searcher_for_FQSP(fq,prng_seq,agent_idn:str,obj_type):
    assert type(fq) == FalseQuestionTypeSP
    assert agent_idn in {"subject","questioner"} 

    FQSP_prng_assignment = FQSP_prng_assignment_function_(agent_idn)
    FQSP_env_cmp_solution = FQSP_env_cmp_solution_function_(agent_idn,obj_type)
    FQSP_env_solution_fetch = FQSP_env_solution_fetch_function_(agent_idn,obj_type)
    FQSP_env_cmp_solution = FQSP_env_cmp_solution_function_(agent_idn,obj_type)

    return SimulationSolutionSearch(fq,FQSP_env_run,prng_seq,\
        FQSP_prng_assignment,FQSP_env_mode_shift_function,\
        FQSP_env_solution_fetch,FQSP_env_cmp_solution,verbose=True) 