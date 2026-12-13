from falses.spec_chain import * 

class FCAgentTypeS:

    def __init__(self,prg):
        assert type(prg) in {MethodType,FunctionType}

        self.prg = prg 
        return 

    def process_spec(self,S):
        assert type(S) == SpeculationChainTypeUSGFM
        return S.exec(self.prg)

    def accept_spec_node(self,node_idn,score):
        if type(score) == type(None): 
            return (node_idn,True) 
        assert type(score) == tuple and len(score) == 2 

        return (node_idn,score[0] - score[1] < 0)