from .false_claim_agents_ar import * 
from morebs2.numerical_generator import prg_to_LCG_stack,prg_to_prg__LCG_sequence__v2,merge_two_prgs

DEFAULT_FALSE_CLAIM_TYPE_AR_MAX_ELEMENTS = 14  

"""
(F)alse (C)laim Type (A)ction-(R)elational. 

Automaton is an extension of False Claim Type Interpretive. 
NOTE: see file<automatons.false_claim_i> for more details. 

            -------------
              mechanisms
            -------------
    (I) Agent Control Over Element and Instability Vectors 

This automaton, as in False Claim Type Interpretive, focuses on the metric of instability 
accumulated by the `claimant` and `subject`. Each of them are to minimize their own instability 
during the course of the automaton's run. 

The map `e2control_map` contains 
    element idn -> (control of element by claimant, control of element by subject). 
The control value is in the range [0.,1.], and the claimant and subject control over an 
element have to sum up to 1.0. The instability vector of an arbitrary existing 
element `e_x`, given its total initial instability vector V_x and control value c, is 
    V_x * (1 - c). 
This instability vector is transferred over to the appropriate agent, in the event where 
`e_x` is in use. These instability vectors, identical in transformation process to those 
in False Claim Type I, activate once all of their non-zero elements are at least 1.0. 

The <tri_prng> pseudo-random number generator is used in this automaton to assign control 
values of the starting elements to the `claimant` and `subject`. Every element that proceeds 
from these starting (base) elements are formed through prior elements, in the manner of a
constituency tree. As such, the agent control values of any non-base element are the average 
control values of its constituent elements. 

    (II) Agent Predictive Analytics in Decision-Making 

In order for the `claimant` and `subject` to be accurate in their predictive analytics, before 
making their moves, the agents require knowledge of two classes of variables: 
- their control (single real number in [0.,1.]) over an element 
- the cumulative instability (single non-negative real number) of an element. 

The initializing parameter of this automaton, `agent_info_ratio`, determines the number of 
elements that the `claimant` and `subject` can know. The assignment of the knowledge of these 
elements' control and cumulative instability is done through the <tri_prng>. 

Note that the <FCAgentTypeAR> can operate by exactly one of "control" (preference for maximal) 
or "instability" (preference for minimal) for predictive analytics, at any point in time. In the 
operation of this automaton, their variable<FCAgentTypeAR.ptype> is kept constant. 

See file<automatons.false_claim_agents_ar> for details on how the agents conduct their predictive 
analytics. Agents can still conduct prediction in this case of unknown values for elements. Their 
"risk aversion" variable determines the extent by which they consider choosing the option, with 
the unknown element. Methods <FCAgentTypeAR.predict_path_score> and <FCAgentTypeAR.condense_path_score> 
are primary in these calculations. 

            -------------
              procedure 
            -------------

There are two agents, a `claimant` and a `subject`. At every timestamp, `claimant` poses 
a claim, in the form of a map C_m, 

element -> skew vector; 
skew vector a sequence of (column index, index shift). 

This skew vector is the form of a claim in False Claim Type Interpretive. In this Action-Relational 
type, there is instead a map of these skew vectors. Map C_m includes all elements (labels) of the 
current <LabelInterpreterTypeCEE> in usage by both the `claimant` and `subject`.

Once the claim is posed, the `subject` can choose one of two responses: 
- act on the claim, 
- react to the claim. 


    ----------
    act on claim 
    ----------

If `subject` acts on the claim, the "imbalance" from the claim is transferred to the `claimant` 
and `subject`. The "imbalance" from the claim consists of instability vectors of elements that 
are not reached (present at the end index of the S-path) from claim C_m. 

------------------
example: imbalance
-------------------
To illustrate, suppose the square lattice that a claim is based on consists of labels 
l_0,l_1,l_2,l_3, and l_4. 

    l_00 --- ... --- l_04  
     |     |   |      |
    l_10---|...| --- l_14 
     |                |
    l_20---|...| --- l_24 
     |                |
    l_30---|...| --- l_34 
     |                |
    l_40---|...| --- l_44 

Every S-path (skew path), by the code present in <FCClaimantTypeAR.generate_s_path_>, has a 
starting column index and an ending column index of exactly one label, that is, exactly one 
element in {l_0,l_1,l_2,l_3,l_4}. The column indices in between can be multi-labels. Just as 
in False Claim Type I, multi-labels result in new elements. All elements of {l_0,l_1,l_2,l_3,l_4} 
are present as starting column indices. The subset of elements in {l_04,l_14,l_24,l_34,l_44} that 
are not present (excluding multi-labels) at the end indices is the "imbalance". Their instability 
vectors are transferred over to the agents, according to the control values of `e2control_map`. 

NOTE: instability from "imbalance" is not considered in the predictive analytics by any 
<FCAgentTypeAR>.

------------
end example
------------

Then the new element (label) set, by which the `subject` and `claimant` use for a new 
<LabelInterpreterTypeCEE> is: 
- current <LabelInterpreterTypeCEE> + the new elements (multi-labels at column indices) of 
  the claim C_m. 

Both `subject` and `claimant` take direct paths on this new <LabelInterpreterTypeCEE>, thus 
incurring instability vectors, appropriate to their control values, for every element.   

    -----------------
    end: act on claim
    -----------------

    --------------
    react to claim
    --------------

When `subject` reacts to claim, the <LabelInterpreterTypeCEE> does not change for the next 
timestamp. The instability vectors incurred by the `subject` and `claimant` are those of 
new elements, the ones formed through multi-labels of the current <LabelInterpreterTypeCEE>: 
    involved elements := delta(L_t) - L_t; L_t the <LabelInterpreterTypeCEE> at timestamp t.  

    ------------- 
    end: react to claim
    --------------

A `subject`'s decision to act or react to C_m is based on its variable<risk_aversion>, as 
well as its predictions on the values of "instability" XOR "control" from (action,reaction) to C_m. 

NOTE: to avoid elongated computation from complexity of elements, method<limit_elements> called 
      to reset base elements to a subset of the current elements, when the size of the current 
      elements exceeds DEFAULT_FALSE_CLAIM_TYPE_AR_MAX_ELEMENTS. 

------------------------------------------------------------------------------------------------
agent_info_ratio := (r_0,r_1), r_i in [0.,1.]. Ratio values specify the number of instability and 
                control values over the elements the claimant and subject respectively have. 
"""  
# NOTE: over an extensive number of iterations, this automaton is substantially slower than 
#       False Claim Type I. 
class FalseClaimTypeAR: 

    def __init__(self,C:FCClaimantTypeAR,S:FCSubjectTypeI,I:AGChainedLabelInterpreterTypeCEE,\
        agent_info_ratio,prg,verbose:int=0,do_limit_elements:bool=True): 

        assert type(C) == FCClaimantTypeAR
        assert type(S) == FCSubjectTypeAR
        assert type(I) == AGChainedLabelInterpreterTypeCEE
        assert type(agent_info_ratio) == tuple and len(agent_info_ratio) == 2
        assert 0. <= agent_info_ratio[0] <= 1. and 0. <= agent_info_ratio[1] <= 1.
        assert type(prg) in {MethodType,FunctionType} 
        assert type(do_limit_elements) == bool 

        assert C.l_intrp.label_seq == S.l_intrp.label_seq 

        self.claimant = C 
        self.subject = S 
        self.I = I 
        self.agent_info_ratio = agent_info_ratio
        self.prg = prg 
        self.verbose = None  
        self.do_limit_elements = do_limit_elements

        # element idn -> (claimant control,subject control) [sums to 1.0]
        self.e2control_map = dict() 

        self.preproc(verbose) 
        return

    #-------------------------------------- preprocessing methods 

    def preproc(self,verbosity): 
        elements = self.I.current_elements() 
        if self.do_limit_elements: self.limit_elements() 
        self.assign_control_to_elements(elements)

        self.assign_info_to_agents(set(elements),"claimant","instability") 
        self.assign_info_to_agents(set(elements),"subject","instability") 
        self.assign_info_to_agents(set(elements),"claimant","control") 
        self.assign_info_to_agents(set(elements),"subject","control") 

        self.set_verbosity(verbosity) 
        return

    def assign_control_to_elements(self,elements:list): 
        assert type(elements) == list 

        prg_ = self.tri_prng() 

        M_c = dict()
        M_s = dict()
        for q_ in elements: 
            d = round(float(prg_decimal(prg_,[0.,1.])),5) 
            d_ = round(1. - d,5)
            M_c[q_] = d 
            M_s[q_] = d_ 
            self.e2control_map[q_] = (d,d_)
        return

    def set_prg(self,agent:str,prg):
        assert agent in {"claimant","subject","intermediary"} 
        assert type(prg) in {MethodType,FunctionType}

        if agent == "claimant": 
            self.claimant.prg = prg 
        elif agent == "subject": 
            self.subject.prg = prg 
        else: 
            self.prg = prg 

    def set_verbosity(self,verbosity): 
        assert type(verbosity) == int and verbosity in {0,1,2}, "got {}".format(verbosity)
        self.verbose = verbosity 
        self.claimant.verbose = bool(verbosity)
        self.subject.verbose = bool(verbosity) 

    #-------------------------------------------------------------------- 

    """
    main method 
    """
    def __next__(self): 

        if self.verbose: 
            print("\t\t--------------------")
            num_elements = len(self.I.current_elements())
            print("** claimant knowledge for {} elements".format(num_elements))
            print("control: {}, instability: {}\n".format(len(self.claimant.e2control_map),\
                len(self.claimant.i2i_map)))

            print("** subject knowledge for {} elements".format(num_elements)) 
            print("control: {}, instability: {}\n".format(len(self.subject.e2control_map),\
                len(self.subject.i2i_map)))
            print("\t\t=====================")

        M = self.claimant.pose_claim()
        M_ = deepcopy(M)
        labelseq = sorted(M_)
        for label in labelseq: 
            skew_vec = M_[label] 
            self.I.update_with_s_path(label,skew_vec,skew_direction=1,add_to_chain=False) 

        M_ = self.claim_to_i2l_map(deepcopy(M)) 
        r = self.subject.respond_to_claim(M) 

        # case: subject takes action off of the claim 
        if r == 1: 
            self.process_claim_A(M_) 
        # case: subject reacts to the claim 
        else: 
            self.process_claim_R(M_) 

        self.process_instability()
        if self.do_limit_elements: self.limit_elements()

    #-------------------------------------------- processing actions from and reactions to claim 

    def process_claim_A(self,M): 
        if self.verbose: print("\t--- subject acts on claim")
        self.imbalance_from_claim(M)
        self.load_new_intrp(M) 
        self.exec_direct_paths(None)  
        return 

    def process_claim_R(self,M):
        if self.verbose: print("\t--- subject reacts to claim")
        elements = self.elements_from_claim_map(M,only_new_elements=True) 
        self.exec_direct_paths(elements) 
        return 

    def exec_direct_paths(self,elements): 
        self.exec_direct_paths_("subject",elements)
        self.exec_direct_paths_("claimant",elements) 
        return 

    def exec_direct_paths_(self,agent_idn:str,elements=None):
        assert agent_idn in {"subject","claimant"}
        assert type(elements) in {type(None),list,set}

        q = self.subject if agent_idn == "subject" else \
            self.claimant

        # case: default to the entire set of current interpreter's 
        #       elements.
        if type(elements) == type(None): 
            elements = self.I.current_elements()
        self.add_instability_to_agents(elements) 

    #---------------------------------------------------------------------------

    def limit_elements(self): 
        elements = self.I.current_elements() 
        d = len(elements) - DEFAULT_FALSE_CLAIM_TYPE_AR_MAX_ELEMENTS

        q = set(elements) 
        if d > 0: 
            prg_ = prg__single_to_int(self.tri_prng())
            x = modulo_in_range(prg_(),[4,int(DEFAULT_FALSE_CLAIM_TYPE_AR_MAX_ELEMENTS / 1.3)])
            q = set(prg_choose_n(elements,x,prg_,is_unique_picker=True)) 
            self.I.reset_base(q) 
            self.claimant.l_intrp = self.I.I 
            self.subject.l_intrp = self.I.I 

        self.claimant.filter_elements(q)
        self.subject.filter_elements(q)

    """
    converts a claim, a map of 
        element idn -> skew vector 
    to 
        element idn -> (index -> label set). 
    """
    def claim_to_i2l_map(self,M): 
        M_ = dict() 
        for k,v in M.items(): 
            p = self.I.I.label_to_s_path(k,v,1)
            M_[k] = self.I.I.path_to_lmap(p)
        return M_ 

    def imbalance_from_claim(self,M): 
        elements = self.I.current_elements()
        length = len(elements) 

        ends_met = set() 
        for k,v in M.items(): 
            q = deepcopy(v[length-1]) 

            if len(q) != 1: continue 
            ends_met |= q 

        unmet_ends = sorted(set(elements) - ends_met) 
        self.add_instability_to_agents(unmet_ends)

        if self.verbose: 
            print("imbalance of ends={}".format(unmet_ends))
        return 

    def elements_from_claim_map(self,M,only_new_elements:bool=False):
        assert type(only_new_elements) == bool 

        elements = set(M.keys()) 
        for k,v in M.items(): 
            for k,v2 in v.items(): 
                i2 = self.I.constituents_to_label(v2)
                elements |= {i2} 

        if only_new_elements: 
            elements = elements - set(M.keys()) 
        return elements 

    #----------------------------------------- for updating agent database + interpreter 

    """
    updates the agent database of instability and control values for 
    `claimant` and `subject`. 
    """
    def update_agent_db(self,elements):
        unstable_elements = set() 
        control_elements = set() 

        for x in elements: 
            stat_i = not (self.claimant.knows_instability(x) and self.subject.knows_instability(x)) 
            stat_c = not (self.claimant.knows_control(x) and self.subject.knows_control(x)) 

            if stat_i: 
                unstable_elements |= {x} 
            
            if stat_c:
                control_elements |= {x} 
    
        self.assign_info_to_agents(unstable_elements,"claimant","instability") 
        self.assign_info_to_agents(unstable_elements,"subject","instability") 
        self.assign_info_to_agents(control_elements,"claimant","control") 
        self.assign_info_to_agents(control_elements,"subject","control") 
        return 

    def assign_info_to_agents(self,elements:set,agent_idn:str,info_type:str): 
        
        assert agent_idn in {"claimant","subject"}
        assert info_type in DEFAULT_FALSE_CLAIM_PFUNCTION_MAP

        # choose the elements to send info to `agent_idn`        
        l = ceil(self.agent_info_ratio[0] * len(elements)) 
        q0 = []  
        if l > 0: 
            prg_ = prg__single_to_int(self.prg)
            q0 = prg_choose_n(sorted(elements),l,prg_,is_unique_picker=True) 

        ##print("ASSIGNING {} / {}".format(len(elements),l))

        # determine the appropriate function 
        F = None 
        index = 0 if agent_idn == "claimant" else 1 
        if info_type == "control": 
            F = lambda x: self.control_of_element(x)[index]
        else: 
            F = lambda x: round(float(np.sum(self.element_instability_vectors(x)[index])),5) 
        
        D = {q_:F(q_) for q_ in q0} 
        A = self.claimant if agent_idn == "claimant" else \
            self.subject
        A.add_info(D,info_type) 
        return 

    def load_new_intrp(self,M): 
        elements = self.elements_from_claim_map(M)
        elements = sorted(elements)
        L = LabelInterpreterTypeCEE(elements)
        self.I.add_link_v2(L)

        self.claimant.l_intrp = self.I.I 
        self.subject.l_intrp = self.I.I 
        return 

    #---------------------------------------- instability calculations 

    def add_instability_to_agents(self,elements): 
        assert type(elements) in {set,list} 

        for x in elements: 
            cv,sv = self.element_instability_vectors(x) 
            self.claimant.add_ivec(cv)#,x) 
            self.subject.add_ivec(sv)#,x) 

        self.update_agent_db(elements) 

    def process_instability(self):
        self.subject.verbose = bool(self.verbose == 2)
        self.claimant.verbose = bool(self.verbose == 2)

        self.subject.process_instability()
        self.claimant.process_instability()

        self.subject.verbose = bool(self.verbose)
        self.claimant.verbose = bool(self.verbose)

    """
    return:
    - instability vector for claimant, instability vector for subject 
    """ 
    def element_instability_vectors(self,element): 
        q = self.I.element_instability_vec(element)
        q_ = np.array(q) 

        cc,sc = self.control_of_element(element) 
        return (1 - cc) * q_,(1 - sc) * q_

    """
    calculates the `control` of a new `element` for 
    both `claimant` and `subject`, by averaging the 
    control of the `element`'s constituents by 
    the `claimant` and `subject`. 
    """
    def control_of_element(self,element:int): 
        assert type(element) == int 

        if element in self.e2control_map: 
            return self.e2control_map[element] 

        x = self.I.label_to_constituents(element)

        c = [0,0] 
        for x_ in x: 
            q = self.e2control_map[x_]
            c[0] += q[0]
            c[1] += q[1] 

        c0 = round(c[0] / len(x),5)
        c1 = round(c[1] / len(x),5)

        self.e2control_map[element]  = (c0,c1) 
        return self.e2control_map[element] 

    #----------------------------------------------------------------------

    def tri_prng(self): 
        prg_ = merge_two_prgs(self.prg,self.claimant.prg,add)
        return merge_two_prgs(prg_,self.subject.prg,sub)

    def agent_scores(self): 
        return (round(self.claimant.cumulative_instability,5),\
            round(self.subject.cumulative_instability,5))
    

    # NOTE: base elements do not have 0-instability. 
    @staticmethod 
    def generate_instance(label_seq,form_type,delta_mult,prg,\
        claimant_info_ratio,subject_info_ratio,claimant_rnp=(0.5,"control"),\
        subject_rnp=(0.5,"control"),verbose:int=0,do_limit_elements:bool=True): 

        assert len(label_seq) == len(set(label_seq)) 
        assert len(label_seq) > 1 
        assert type(delta_mult) in {int,float}
        assert verbose in {0,1,2}

        c2w_map = {l:float(round(prg_decimal(prg,[0.,1.]),5)) for l in label_seq} 
        cl_intrp = AGChainedLabelInterpreterTypeCEE(c2w_map,prg,form_type,maintain_constant_dim=True)

        num_lcgs = modulo_in_range(int(prg()),[3,7]) 
        claimant_prg = prg_to_LCG_stack(prg,num_lcgs,[add,sub,add]) 
        #claimant_prg = prg_to_prg__LCG_sequence__v2(prg,1,[2+1/17,5-1/39])[0]

        num_lcgs2 = modulo_in_range(int(prg()),[3,7]) 
        subject_prg = prg_to_LCG_stack(prg,num_lcgs2,[add,sub,add]) 
        #subject_prg = prg_to_prg__LCG_sequence__v2(prg,1,[2+1/17,5-1/39])[0]

        iv_update_func = DEFAULT_FALSE_CLAIM_IVEC_DELTA_FUNCTION(delta_mult)
        iv_act_func = DEFAULT_FALSE_CLAIM_IVEC_ACTIVATION

        C = FCClaimantTypeAR(cl_intrp.I,claimant_prg,iv_update_func,iv_act_func,\
            claimant_rnp[0],claimant_rnp[1],verbose=bool(verbose)) 
        
        S = FCSubjectTypeAR(cl_intrp.I,subject_prg,iv_update_func,iv_act_func,\
            subject_rnp[0],subject_rnp[1],verbose=bool(verbose)) 
        ##print("Q: ",C)
        return FalseClaimTypeAR(C,S,cl_intrp,(claimant_info_ratio,subject_info_ratio),\
            prg,verbose,do_limit_elements) 