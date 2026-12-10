from .spec_repr import * 

class SpeculationChainTypeUSGFM:

    def __init__(self,S,i2l_map,prg): 
        self.S = SpeculationReprTypeUSGFM(S,i2f_map,prg)
        self.scache = deque() 
        self.squeue = deque() 