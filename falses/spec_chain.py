from .spec_repr import * 
from xFS_bots.graph_models.path_decomp import * 

DEFAULT_SPECCHAIN_MAX_CHAIN_LENGTH = 999

"""
Speculation Chain Type (U)ndirected (S)imple (G)raph of (F)og or (M)ask. 

Uses a starting <SpeculationReprTypeUSGFM> `S` to compute comparisons 
between speculations by two PRNGs, the internal one that outputs a 
speculation matching the actual and an external PRNG. 
""" 
class SpeculationChainTypeUSGFM:

    def __init__(self,S,prg,chain_prg,max_chain_length=DEFAULT_SPECCHAIN_MAX_CHAIN_LENGTH,\
        verbose:bool=False): 
        assert type(chain_prg) in {MethodType,FunctionType}
        assert type(max_chain_length) == int and max_chain_length > 0 
        self.S = SpeculationReprTypeUSGFM(S,None,prg)
        self.chain_prg = chain_prg 
        self.max_chain_length = max_chain_length
        self.verbose = verbose 

        # queue for falsity 0 
        self.squeue0 = deque()
        # queue for falsity 1 
        self.squeue1 = deque([self.S])
        # queue for falsity 2 
        self.squeue2 = deque()

        self.inaccuracy = [0,0] 
        self.fpos = 0 
        self.fneg = 0 
        self.current_spec_cmp = None 

        self.fin_stat = False 

    #------------------------------------------------------------ 

    """
    main method #1 
    """
    def exec(self,ext_prg): 
        self.current_spec_cmp = None 

        if len(self.squeue1) > 0: 
            self.fin_stat = False  

        if self.fin_stat: 
            return 

        if len(self.squeue1) == 0: 
            self.fin_stat = True 
            return 

        q = self.squeue1.popleft() 

        q.exec(True) 
        actual,got = q.exec_cmp(ext_prg)

        # send feedback 
        aseq = expr_string_to_setseq(actual)
        gseq = expr_string_to_setseq(got) 
        D = self.cmp_expr_sequences(q,aseq,gseq)

        self.process_false_paths_(False) 
        self.process_false_paths_(True)

        if self.verbose:
            print("-" * 100)

        return D 

    #----------------------------------- comparing CNF expressions 

    """
    compares two sequences `actual_expr_seq` and `got_expr_seq`, 
    representations of a fog XOR mask over the `npath` in `spec`. 
    """
    def cmp_expr_sequences(self,spec,actual_expr_seq,got_expr_seq): 
        assert type(spec) == SpeculationReprTypeUSGFM        
        assert len(actual_expr_seq) == len(got_expr_seq) == len(spec.S.npath) 

        D = dict() 
        if self.verbose: print("[!] comparing speculation")
        for i in range(len(spec.S.npath)): 
            n = spec.S.npath[i] 
            f = spec.node_falsity(n)
            l = spec.index_label(i)

            nodeset0 = actual_expr_seq[i] 
            nodeset1 = got_expr_seq[i] 

            s0 = set([int(q) for q in nodeset0])
            s1 = set([int(q) for q in nodeset1]) 

            if f == 0: 
                if self.verbose: 
                    print("node {},label {} of false -".format(n,l))
                self.add_false_PN_subgraph(s0,False)
            elif f == 2: 
                if self.verbose: 
                    print("node {},label {} of false +".format(n,l))
                self.add_false_PN_subgraph(s1,True)
            else: 
                q,q1 = self.cmp_two_expr(f,l,s0,s1) 
                if self.verbose: 
                    print("node {},label {}: inaccuracy -> {}".format(\
                        n,l,q1))                
                self.inaccuracy[0] = round(self.inaccuracy[0] + q1,5) 
                self.inaccuracy[1] += 1 
                D[i] = q  
            
            if self.verbose:
                print("* actual -> {}\n* expected -> {}".format(s0,s1))
                print() 
        self.current_spec_cmp = D 
        return D 

    """
    return: 
    - [0] 
        [0] path decomposition for `nodeset1`,
        [1] comparative errors of path decomposition w/ `nodeset0`:
            false positive nodes, 
            false negative nodes, 
        [2] false positive paths, 
        [3] false negative paths,
        [4] falsity (0|1|2),
        [5] label. 
      [1] 
        inaccuracy.
    """
    def cmp_two_expr(self,falsity,label,nodeset0,nodeset1):
        assert falsity in {0,1,2} 

        c0,c1,c2,c3,c4 = self.cmp_two_subgraphs(nodeset0,nodeset1)
        return (c0,c1,c2,c3,falsity,label),c4 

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
      [4] inaccuracy.
    """
    def cmp_two_subgraphs(self,nodeset0:set,nodeset1:set): 

        G0 = self.nodeset_to_subgraph(nodeset0)
        G1 = self.nodeset_to_subgraph(nodeset1)

        pseq0 = self.decompose_graph_to_paths(G0,False)
        pseq1 = self.decompose_graph_to_paths(G1,True) 
        ls = [len(pseq0),len(pseq1)]
        l = min(ls)

        cmp_errs = [] 
        err = 0.
        for i in range(l): 
            q0 = set(pseq0[i].p)
            q1 = set(pseq1[i].p) 

            false_pos_nodes = q1 - q0
            false_neg_nodes = q0 - q1

            err += (len(false_pos_nodes) + len(false_neg_nodes)) / (len(q0) + len(q1))
            cmp_errs.append((false_pos_nodes,false_neg_nodes))
        err = zero_div(err,l,0.)

        # false negatives may exist 
        if l == ls[0]: 
            q = pseq1[l:]
            return pseq1,cmp_errs,q,[],err
        
        # false positives may exist 
        q = pseq0[l:] 
        return pseq1,cmp_errs,q,[],err 

    #------------------------------- used for adding more <SpeculationReprTypeUSGFM> links 
    #------------------------------- to the queues. 

    def add_spec_to_queue(self,node_idn):
        assert node_idn in self.current_spec_cmp 
        
        q = self.current_spec_cmp[node_idn] 

        if self.verbose: 
            print("[!] adding speculation on node {}".format(node_idn))

        l = q[5] 
        for i,p in enumerate(q[0]): 
            if i >= len(q[1]): break 

            fp_nodeset = q[1][i][0] 
            fn_nodeset = q[1][i][1] 
            self.add_spec_by_info(p,l,fp_nodeset,fn_nodeset)
        return 

    def add_spec_by_info(self,P:NodePath,label,fp_nodeset:set,fn_nodeset:set): 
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
        prg_ = self.spec_prng()
        if self.S.stype == "fog": 
            q = CNFGraphFog(P,self.S.S.is_dsg,self.S.S.sg_nodesize_range,self.S.S.ec_range,prg_) 
        else: 
            prior_conn = round(modulo_in_range(self.chain_prg(),\
                DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE) / 2.,5) 
            prior_potential = round(modulo_in_range(self.chain_prg(),\
                DEFAULT_SPECREPR_MASK_EDGE_CONN_RANGE) / 2.,5)
            q = CNFGraphMask(P,self.S.S.G,\
                prior_connectivity=prior_conn,prior_potential=prior_potential,prng=prg_)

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
        s = SpeculationReprTypeUSGFM(q,i2l_map,prg_,n2fstat_map)
        self.squeue1.append(s) 

        while len(self.squeue1) > self.max_chain_length: 
            self.squeue1.popleft() 

        return s 

    def add_false_PN_path(self,P:NodePath,is_false_pos:bool): 
        assert type(is_false_pos) == bool 

        if is_false_pos: 
            self.squeue2.append(P) 
            return 
        self.squeue0.append(P) 

    def add_false_PN_subgraph(self,nodeset:set,is_false_pos:bool):
        assert type(is_false_pos) == bool 

        G = self.nodeset_to_subgraph(nodeset)
        pseq = self.decompose_graph_to_paths(G,True)

        if is_false_pos: 
            self.squeue2.extend(pseq) 
            return 
        self.squeue0.extend(pseq)

    #-----------------------------------------------------------------------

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

    #--------------------- used for calculating and retrieving scores pertaining 
    #--------------------- to speculation 

    """
    used for processing paths in `squeue0` and `squeue2`. 
    """ 
    def process_false_paths_(self,is_false_pos:bool):
        assert type(is_false_pos) == bool 

        X = self.squeue2 if is_false_pos else self.squeue0
        s = 0 
        while len(X) > 0: 
            s += len(X.popleft()) 
        
        if is_false_pos: 
            self.fpos += s 
            return 
        self.fneg += s 
        return

    def score_of_spec_node(self,idn,is_total_score:bool=True):
        assert idn in self.current_spec_cmp 
        assert type(is_total_score) == bool 

        q = self.current_spec_cmp[idn] 

        fp,fn = 0,0 
        for ce in q[1]: 
            fp += len(ce[0])
            fn += len(ce[1]) 

        if not is_total_score:
            return fp,fn 

        for x in q[2]: 
            fp += len(x) 

        for x in q[3]: 
            fn += len(x) 

        return fp,fn

    def spec_prng(self): 
        return self.S.S.prg if self.S.stype == "fog" else self.S.S.prng 

    @staticmethod 
    def generate_instance(stype:str,spec_prg,chain_prg,\
        max_chain_length=DEFAULT_SPECCHAIN_MAX_CHAIN_LENGTH,\
        verbose=False):

        assert stype in {"fog","mask"}

        if stype == "fog": 
            s = SpeculationReprTypeUSGFM.generate_CNFFog(spec_prg)
        else: 
            s = SpeculationReprTypeUSGFM.generate_CNFMask(spec_prg)
        return SpeculationChainTypeUSGFM(s,spec_prg,chain_prg,max_chain_length,\
            verbose)