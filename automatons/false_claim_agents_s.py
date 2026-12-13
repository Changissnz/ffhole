from falses.spec_chain import * 

"""
(F)alse (C)laim Agent Type (S)peculation. 
"""
class FCAgentTypeS:

    def __init__(self,prg):
        assert type(prg) in {MethodType,FunctionType}

        self.prg = prg 
        # [0] inaccuracy 
        #   [0] error  
        #   [1] total units 
        # [1] false positive 
        # [2] false negative 
        self.score = None 
        return 

    def process_spec(self,S):
        assert type(S) == SpeculationChainTypeUSGFM
        return S.exec(self.prg)

    def accept_spec_node(self,node_idn,score):
        if type(score) == type(None): 
            return (node_idn,True) 
        assert type(score) == tuple and len(score) == 2 

        return (node_idn,score[0] - score[1] < 0)

    def update_score(self,S): 
        assert type(S) == SpeculationChainTypeUSGFM

        q0 = S.inaccuracy
        q1 = S.fpos
        q2 = S.fneg 
        self.score = (q0,q1,q2)