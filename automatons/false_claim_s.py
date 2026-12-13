from .false_claim_agents_s import * 
from morebs2.numerical_generator import merge_two_prgs,prg_decimal
from operator import add 

class FalseClaimTypeS:

    def __init__(self,C:SpeculationChainTypeUSGFM,S:FCAgentTypeS,feedback_ratio:float):
        assert type(C) == SpeculationChainTypeUSGFM
        assert type(S) == FCAgentTypeS 
        assert 0. <= feedback_ratio <= 1.
        self.C = C 
        self.S = S 
        self.feedback_ratio = feedback_ratio
        return 

    def __next__(self): 
        if self.C.fin_stat: 
            return 

        D = self.S.process_spec(self.C) 
        prg = merge_two_prgs(self.C.chain_prg,self.S.prg,add) 

        nodeseq = prg_seqsort(sorted(D.keys()),prg) 

        for k in nodeseq: 
            x = prg_decimal(prg,[0.,1.]) 

            score = None 
            if x < self.feedback_ratio: 
                score = self.C.score_of_spec_node(k,is_total_score=False)  
            stat = self.S.accept_spec_node(k,score)

            if stat[1]: 
                self.C.add_spec_to_queue(stat[0])

    @staticmethod 
    def generate_instance(agent_prg,feedback_ratio,stype:str,\
        spec_prg,chain_prg,max_chain_length=DEFAULT_SPECCHAIN_MAX_CHAIN_LENGTH):

        A = FCAgentTypeS(agent_prg) 
        C = SpeculationChainTypeUSGFM.generate_instance(stype,spec_prg,chain_prg,max_chain_length)
        return FalseClaimTypeS(C,A,feedback_ratio)
