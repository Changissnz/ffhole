from xFS_bots.graph_models.graph_gen_v2 import * 
from xFS_bots.quant.cnf_mask import * 
from xFS_bots.quant.cnf_fog import * 
from xFS_bots.graph_models.path_induction_v2 import * 

DEFAULT_SPECREPR_MASK_NODESIZE_RANGE = [200,851] 
DEFAULT_SPECREPR_MASK_PARTSIZE_RANGE = [10,16] 

DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE = [0.18,0.6]
DEFAULT_SPECREPR_MASK_SG_CONN_RANGE = [0.12,0.23]  

DEFAULT_SPECREPR_FOG_NODESIZE_RANGE = [10,26]
DEFAULT_SPECREPR_FOG_SG_NODESIZE_RANGE = [10,20] 

"""
Speculation Representation Type (U)ndirected (S)imple (G)raph of (F)og or (M)ask. 

Using `S`, either a <CNFGraphFog> or a <CNFGraphMask>, speculation process, via 
method<exec>, produces a graph, represented in conjunctive normal form (CNF). 

------------- 

        **The Data Structures Involved** 
Any fog or mask has a basis of a <NodePath> P. 

The graph of a fog starts out as P. Iterating through every node n of P, the fogging 
process produces a subgraph that contains n. This subgraph is added to the ongoing 
graph G. After the iteration, the finalized G is the fog over P. 

For a mask, there is additionally an initial graph G that contains P. The masking process 
produces a subgraph G' in G, and G' also contains P. 

------------- 

The `i2l_map` is used in cases of speculation chains. The class<SpeculationChainTypeUSGFM> 
sets this map for any additional <SpeculationReprTypeUSGFM> to continue a chain of attribution, 
from the current <SpeculationReprTypeUSGFM> to a node of the basis path from the parent 
<SpeculationReprTypeUSGFM>. 

The `n2f_map` (node-to-falsity) is also used by a <SpeculationChainTypeUSGFM>, to determine 
how the child speculation processes from a node of P is to be processed. 
"""
class SpeculationReprTypeUSGFM: 

    # NOTE: does not check parameters of CNFGraphFog|CNFGraphMask.
    def __init__(self,S,i2l_map,prg,n2fstat_map=dict()): 
        assert type(S) in {CNFGraphFog,CNFGraphMask}
        assert type(n2fstat_map) == dict 
        for k,v in n2fstat_map.items(): 
            assert k in S.npath.p 
            assert v in {0,1,2}

        self.S = S 
        self.prg_ = None 
        # node index -> label map 
        self.i2l_map = None 
        self.stype = None 

        self.set_prg(prg) 
        # node -> 0::(False Negative)|1::(True)|2::(False Positive)
        self.n2fstat_map = n2fstat_map
        self.preproc(i2l_map) 

        # most recent speculation, represented as a stringized CNF expression.
        self.recent_spec = None 

    #---------------------------------------------------------------------

    """
    main method #1.1 

    return:
    - stringized CNF expression, every variable a node of the speculation (fog or mask). 
    """
    def exec(self,save_to_mem:bool):
        assert type(save_to_mem) == bool 
        q = None 
        if type(self.S) == CNFGraphFog: 
            self.S.fog() 
            q = self.S.cnf_form()
        else: 
            self.S.mask() 
            q = self.S.to_cnf_expr()
        
        if save_to_mem:
            self.recent_spec = q 
        return q 

    """
    main method #1.2 

    Outputs two speculations, the `recent_spec` from the 
    internal PRNG and the speculation from `ext_prg`. 
    """
    def exec_cmp(self,ext_prg): 
         
        self.prg_ = self.S.prg if self.stype == "fog" \
            else self.S.prng 
        self.set_prg(ext_prg) 

        q = self.exec(save_to_mem=False) 

        self.set_prg(self.prg_)  
        self.prg_ = None 
        return self.recent_spec,q 

    #---------------------------------------------------------------------

    def preproc(self,i2l_map): 
        q = self.S.npath.p 

        # case: node-to-label map is None, every node in path assigned an 
        #       integer label, starting from 0. 
        if type(i2l_map) == type(None): 
            i2l_map = dict() 

            for i in range(len(q)): 
                i2l_map[i] = i   
        else: 
            assert type(i2l_map) in {dict} 
            assert sorted(i2l_map.keys()) == [i for i in range(0,len(q))]
        self.i2l_map = i2l_map
        self.stype = "fog" if type(self.S) == CNFGraphFog else "mask"
        return 

    def set_prg(self,prg): 
        assert type(prg) in {MethodType,FunctionType} 

        if self.stype == "mask":
            self.S.prng = prg 
        else: 
            self.S.prg = prg 
        return

    """
    return:
    - 0|1|2, if `idn` not in map, outputs default of 1. 
    """
    def node_falsity(self,idn): 
        assert idn in self.S.npath.p 

        if idn not in self.n2fstat_map: 
            return 1 
        return self.n2fstat_map[idn]

    def index_label(self,index):
        assert index in self.i2l_map
        return self.i2l_map[index]

    #---------------------------------------------------------------------

    @staticmethod
    def generate_CNFFog(prg): 
        num_nodes = modulo_in_range(int(prg()),DEFAULT_SPECREPR_FOG_NODESIZE_RANGE)
        nodeseq = [i for i in range(num_nodes * 2)] 

        prg_ = prg__single_to_int(prg)
        nodeseq_ = prg_choose_n(nodeseq,num_nodes,prg_,is_unique_picker=True)
        W = [1] * (len(nodeseq_) - 1)
        npath = NodePath.preload(nodeseq_,W)

        return CNFGraphFog(npath,is_dsg=False,\
            sg_nodesize_range=DEFAULT_SPECREPR_FOG_NODESIZE_RANGE,\
            edge_conn_range=DEFAULT_SPECREPR_MASK_SG_CONN_RANGE,prg=prg)

    @staticmethod
    def generate_CNFMask(prg):
        assert type(prg) in {MethodType,FunctionType} 

        # generate the graph 
        num_nodes = modulo_in_range(int(prg()),DEFAULT_SPECREPR_MASK_NODESIZE_RANGE)
        partition_size = modulo_in_range(int(prg()),DEFAULT_SPECREPR_MASK_PARTSIZE_RANGE)
        is_uniform_part = True 
        is_dsg = False  
        edge_conn_range = round(modulo_in_range(prg(),\
            DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE),5)

        sg2sg0 = round(modulo_in_range(prg(),\
            DEFAULT_SPECREPR_MASK_SG_CONN_RANGE),5)
        sg2sg1 = round(modulo_in_range(prg(),\
            DEFAULT_SPECREPR_MASK_SG_CONN_RANGE),5)
        sg2sg_conn_ratios = [sg2sg0,sg2sg1]

        J = GraphGenTypeCSG(num_nodes,partition_size,is_uniform_part,is_dsg,\
            DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE,sg2sg_conn_ratios,prg) 
        J.full_run() 

        # choose a path through the chained subgraphs. 
        full_induction = True 
        X = PathInductionV2(dict(),J.G.dg,prg,num_paths_per_pair=2,full_induction=full_induction,\
            max_search_size=5000,max_node_frequency_per_path=20)

        q = J.sg_info_map[0]
        q0_ = sorted(q[1]) 
        j = int(prg()) % len(q0_) 
        start_node_ = q0_[j]

        X.add_subgraph_paths(q[0],start_node_)

        for i in range(1,partition_size): 
            q1 = J.sg_info_map[i][0]
            q0 = J.sg_info_map[i-1][1] 
            q = q1 | q0 

            q0_ = sorted(q0) 
            j = int(prg()) % len(q0_) 
            start_node = q0_[j]

            X.add_subgraph_paths(q,start_node) 

        q = J.sg_info_map[partition_size-1]
        q0_ = sorted(q[2]) 
        j = int(prg()) % len(q0_) 
        end_node = q0_[j]

        ps = X.paths_between_nodes(start_node_,end_node,5,False)
        i = int(prg()) % len(ps) 
        P = ps[i] 

        # now, to generate the CNF mask 
        prior_conn = round(modulo_in_range(prg(),\
            DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE) / 2.,5) 
        prior_potential = round(modulo_in_range(prg(),\
            DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE) / 2.,5)

        return CNFGraphMask(P,J.G.dg,prior_conn,prior_potential,prg)  