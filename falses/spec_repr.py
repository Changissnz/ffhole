from xFS_bots.graph_models.graph_gen_v2 import * 
from xFS_bots.quant.cnf_mask import * 
from xFS_bots.quant.cnf_fog import * 

"""
"""
class SpeculationReprTypeUSGFM: 

    def __init__(self,npath:NodePath,G:defaultdict):
        assert type(npath) == NodePath
        assert type(G) in {defaultdict,type(None)}

        self.npath = npath 
        self.G = G 
        return 

    @staticmethod
    def generate_CNFFog():


        return -1 

    @staticmethod
    def generate_CNFMask(): 
        return -1 