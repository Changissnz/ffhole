from .spec_repr import * 
from xFS_bots.graph_models.path_decomp import * 

class SpeculationChainTypeUSGFM:

    def __init__(self,S,prg,chain_prg): 
        assert type(chain_prg) in {MethodType,FunctionType}
        self.S = SpeculationReprTypeUSGFM(S,None,prg)
        self.chain_prg = chain_prg 
        self.scache = deque([self.S])  
        self.squeue = deque() 

    def exec(self,ext_prg): 
        q = self.scache.popleft() 

        q.exec(True) 
        actual,got = q.exec_cmp(ext_prg)

        # send feedback 
        aseq = expr_string_to_setseq(actual)
        gseq = expr_string_to_setseq(got) 
        return self.cmp_expr_sequences(q,aseq,gseq)

    def cmp_expr_sequences(self,spec,actual_expr_seq,got_expr_seq): 
        assert type(spec) == SpeculationReprTypeUSGFM        
        assert len(actual_expr_seq) == len(got_expr_seq) == len(spec.S.npath) 

        D = dict() 
        for i in range(len(spec.S.npath)): 
            n = spec.S.npath[i] 
            f = spec.node_falsity(n)
            l = spec.index_label(i)

            nodeset0 = actual_expr_seq[i] 
            nodeset1 = got_expr_seq[i] 

            D[i] = self.cmp_two_expr(f,l,nodeset0,nodeset1) 
        return D 

    """
    return: 
    - [0] path decomposition for `nodeset1`,
      [1] comparative errors of path decomposition w/ `nodeset0`:
        false positive nodes, 
        false negative nodes, 
      [2] false positive paths, 
      [3] false negative paths,
      [4] falsity (0|1|2),
      [5] label. 
    """
    def cmp_two_expr(self,falsity,label,nodeset0,nodeset1):
        assert falsity in {0,1,2} 

        s0 = set([int(q) for q in nodeset0])
        s1 = set([int(q) for q in nodeset1]) 

        c0,c1,c2,c3 = self.cmp_two_subgraphs(s0,s1)
        return (c0,c1,c2,c3,falsity,label)

    """ 
    nodeset0 := actual nodeset 
    nodeset1 := got nodeset 

    return: 
    - [0] path decomposition for `nodeset1`,
      [1] comparative errors of path decomposition w/ `nodeset0`:
        false positive nodes, 
        false negative nodes, 
      [2] false positive paths, 
      [3] false negative paths. 
    """
    def cmp_two_subgraphs(self,nodeset0:set,nodeset1:set): 

        G0 = self.nodeset_to_subgraph(nodeset0)
        G1 = self.nodeset_to_subgraph(nodeset1)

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

        G = self.S.S.G
        return MicroGraph(G).subgraph_by_nodeset_(N).dg 

    def add_spec(self,P:NodePath,label,falsity,fp_nodeset:set,fn_nodeset:set): 
        assert type(P) == NodePath 

        assert type(fp_nodeset) == set 
        assert type(fn_nodeset) == set 

        q = None 

        # case: false negatives exist, add the ordered sequence of false negatives to 
        #       the end of `P`. 
        if len(fn_nodeset) > 0: 
            fn_nodeseq = sorted(fn_nodeset)
            x = [1] * (len(fn_nodeseq) - 1)
            P2 = NodePath.preload(fn_nodeseq,x) 
            P.add_path_v2(P2) 

        # instantiate another fog or mask. 
        if self.S.stype == "fog": 
            q = CNFGraphFog(P,self.S.S.is_dsg,self.S.S.sg_nodesize_range,self.S.S.ec_range,self.S.S.prg) 
        else: 
            prior_conn = round(modulo_in_range(prg(),\
                DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE) / 2.,5) 
            prior_potential = round(modulo_in_range(prg(),\
                DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE) / 2.,5)
            q = CNFGraphMask(P,self.S.S.G,\
                prior_connectivity=prior_conn,prior_potential=prior_potential,prng=self.S.S.prng)

        # instantiate index-to-label map and node-to-falsity map
        i2l_map = {i:label for i in range(len(P))} 

        n2fstat_map = {} 
        nodeset = set(P.p) 

        for n in nodeset: 
            if n in fp_nodeset: 
                n2fstat_map[n] = 2
            elif n in fn_nodeset: 
                n2fstat_map[n] = 0
            else: 
                n2fstat_map[n] = 1
        return SpeculationReprTypeUSGFM(q,i2l_map,self.S.S.prg,n2fstat_map)