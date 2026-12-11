from .spec_repr import * 

class SpeculationChainTypeUSGFM:

    def __init__(self,S,i2l_map,prg,chain_prg): 
        assert type(chain_prg) in {MethodType,FunctionType}

        self.S = SpeculationReprTypeUSGFM(S,i2f_map,prg)
        self.chain_prg = chain_prg 
        self.scache = deque([self.S])  
        self.squeue = deque() 

    def exec(self,ext_prg,feedback_prg): 
        q = self.scache.popleft() 

        q.exec(True) 
        actual,got = q.exec_cmp(ext_prg)

        # send feedback 
        aseq = expr_string_to_setseq(actual)
        gseq = expr_string_to_setseq(got) 
        return self.cmp_expr_sequences(aseq,gseq)

    def cmp_expr_sequences(self,actual_expr_seq,got_expr_seq): 
        s0 = expr_string_to_setseq(actual_expr_seq)
        s1 = expr_string_to_setseq(got_expr_seq)
        assert len(s0) == len(s1) 

        D = dict() 
        for i,(s0_,s1_) in enumerate(zip(s0,s1)): 
            c0,c1,c2,c3 = self.cmp_two_subgraphs(s0,s1)
            D[i] = (c0,c1,c2,c3)
        return D 

    """ 
    nodeset0 := actual nodeset 
    nodeset1 := got nodeset 

    - [0] path decomposition for `nodeset1`,
      [1] comparative errors of path decomposition w/ `nodeset0`,
      [2] false positive paths, 
      [3] false negative paths. 
    """
    def cmp_two_subgraphs(self,nodeset0:set,nodeset1:set): 

        G0 = self.nodeset_to_subgraph(nodeset0)
        G1 = self.nodeset_to_subgraph(nodeset0)

        pseq0 = self.decompose_graph_to_paths(G0,False)
        pseq1 = self.decompose_graph_to_paths(G1,True) 
        ls = [len(pseq0),len(pseq1)]
        l = min(ls)

        cmp_errs = [] 
        for i in range(l): 
            q0 = set(pseq0[i].p)
            q1 = set(pseq1[i].p) 

            false_pos_nodes = q1 - q0
            false_neg_nodes = q0 - q1
            
            cmp_errs.append((false_pos_nodes,false_neg_nodes)) 

        # false negatives may exist 
        if l == ls[0]: 
            q = pseq1[l:]
            return pseq1,cmp_errs,q,[] 
        
        # false positives may exist 
        q = pseq0[l:] 
        return pseq1,cmp_errors,q,[] 

    def decompose_graph_to_paths(self,G,shift_prng_index:bool): 
        assert type(shift_prng_index) == bool 

        if shift_prng_index:
            q = self.chain_prg
        else: 
            q = deepcopy(self.chain_prg) 

        is_bfs = bool(int(q()) % 2)

        P = PathDecompTypeEO(G,ascending_order=False,start_node=None,\
            is_bfs=True,prg=q,verbose=False) 
        P.decompose() 
        return P.path_seq 

    def nodeset_to_subgraph(self,N:set): 
        assert type(N) == set 

        G = self.S.G
        return MicroGraph(G).subgraph_by_nodeset_(N).dg 