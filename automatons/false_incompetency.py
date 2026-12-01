from .incompetent_agents import * 
from morebs2.numerical_generator import prg_to_LCG_stack

# NOTE: used specifically for False Incompetency 
def summarize_boolean_action_map(idn_to_boolvec,selected_indices): 

    bools = [] 
    for i in selected_indices:
        c = 0  
        for v in idn_to_boolvec.values(): 
            c += int(v[i]) 

        bools.append((c / len(idn_to_boolvec)) >= 0.5)
    return bools  

DEFAULT_FALSE_INCOMPETENCY_CYCLE_SIZE_RANGE = [6,16] 
DEFAULT_FALSE_INCOMPETENCY_ITER_PER_DEMAND_RANGE = [10,31]
DEFAULT_FALSE_INCOMPETENCY_NUM_DEMANDS_RANGE = [4,15] 

"""
Automaton that acts as an environment for the activity of two classes of agents:
(I) a `demander` <FIDemander>; `demander` demands a group of k agents to demonstrate
    its competence in executing tasks, formatted as a vector V_i of iterations. 
(II) a group of k agents, <IncompetentAgentGroupTypeDEGD>. Agents demonstrate and 
     execute actions according to the demands (number of iterations) given to them 
     by the `demander`.

The below procedure is used for False Incompetency. 
- the `demander` demands every agent of `igroup` to demonstrate its actions over m  
  iterations. 
- `demander` receives a map with information on that demonstration, 
    agent idn -> matrix of shape (2,m), 
        [0] contradiction mode, {-1,0,1,2},
        [1] uncertainty towards observer (the `demander`), [0.,1.] 
- `demander` predicts the subset of indices I of those m iterations would yield 
   executive actions from `igroup` that output TRUE, by majority vote. 
- `igroup` executes its actions over m iterations, and `demander` is supposed to 
   select the subset of those iterations it predicts output TRUE. 

    **Demander objective** 
Objective is for demander to select the executive actions A such that 
    COUNT(A,true) - COUNT(A,false) 
is the greatest possible given V_i, the vector of number of iterations per 
demand. 

NOTE: see file<automatons.incompetent_agents> for the mathematics behind this 
decision-making. 
"""
class FalseIncompetency:

    def __init__(self,demander:FIDemander,igroup:IncompetentAgentGroupTypeDEGD): 
        assert type(demander) == FIDemander
        assert type(igroup) == IncompetentAgentGroupTypeDEGD

        self.demander = demander 
        self.igroup = igroup 

        self.di_index = 0
        self.fin_stat = False  

        self.results = Counter([])
        return 

    """
    main method
    """ 
    def __next__(self):
        return self.exec_next_demand()

    """
    There are k different agents in the `igroup`. In cases of `agent_idn` 
    being "executives", the `prg` generates k PRNGs independent of each 
    other. Each of these k PRNGs are a stack of 3-5 LCGs, parameters from 
    the output values of `prg`. 
    """
    # NOTE: this is a wonky function. 
    def set_prg(self,agent_idn:str,prg): 
        assert agent_idn in {"demander","executives"} 
        assert type(prg) in {MethodType,FunctionType}

        if agent_idn == "demander": 
            self.demander.prg = prg 
            return 

        l = len(self.igroup) 
        prng_map = {}
        for i in range(l): 
            x = modulo_in_range(int(prg()),[3,6])
            prng_map[i] = prg_to_LCG_stack(prg,x,[add,sub,mul]) 
        self.igroup.set_prg(prng_map)   

    def exec_next_demand(self):
        if self.fin_stat == True: 
            return 

        if self.di_index >= len(self.demander.demand_iterations_seq):
            self.fin_stat = True 
            return 

        D = self.demander.demand_iterations_seq[self.di_index] 

        # execute demonstration 
        ext_prg = self.demander.prg 
        M = self.igroup.demonstrate(D,ext_prg) 

        #   demander receives demo results 
        self.demander.recv_demonstration_dict(M)
        M2 = self.igroup.demo_results() 
        I = self.demander.calculate_accept_indices(M2)

        # process demander selection of agent results 
        R = self.igroup.execute()
        results = summarize_boolean_action_map(R,I)

        # add to cumulative results 
        c = Counter(results) 
        self.results += c 
        self.di_index += 1 

    def score(self): 
        return self.results[True] - self.results[False] 

    @staticmethod 
    def generate_instance(num_cycles,prg): 
        assert type(num_cycles) == int 
        if not (DEFAULT_FALSE_INCOMPETENCY_CYCLE_SIZE_RANGE[0] <= num_cycles < \
            DEFAULT_FALSE_INCOMPETENCY_CYCLE_SIZE_RANGE[1]): 
            num_cycles = modulo_in_range(num_cycles,DEFAULT_FALSE_INCOMPETENCY_CYCLE_SIZE_RANGE)

        G = IncompetentAgentGroupTypeDEGD.generate_instance(num_cycles,prg)

        demand_iterations_seq = [] 
        prg_ = prg__single_to_int(prg) 
        num_demands = modulo_in_range(prg_(),DEFAULT_FALSE_INCOMPETENCY_NUM_DEMANDS_RANGE) 

        for _ in range(num_demands):
            q = modulo_in_range(prg_(),DEFAULT_FALSE_INCOMPETENCY_ITER_PER_DEMAND_RANGE)
            demand_iterations_seq.append(q) 
        
        prg1 = prg_to_LCG_stack(prg,7,[add,sub]) 
        D = FIDemander(demand_iterations_seq,prg1)

        return FalseIncompetency(D,G) 