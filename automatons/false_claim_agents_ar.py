from .false_claim_agents_i import * 
from morebs2.numerical_generator import prg_seqsort_ties

DEFAULT_FALSE_CLAIM_TYPE_AR_CLAIM_NUM_PATH_ATTEMPTS = 4 

"""
function specially allocated for False Claim Type AR. 

Converts a path score, consisting of 
[0] control score (cumulative weights of known), 
[1] number of unknowns, 
[2] number total, 

to a float in [0.,1.], in consideration of `risk_aversion`, 
a variable such that (1 - `risk_aversion`) is the weight 
assigned to unknowns. 

Used for gauging agent "control" over an element, based on 
`pscore`. 
"""
def path_score_to_singleton__FCTAR(pscore,risk_aversion):
    assert 0. <= risk_aversion <= 1. 
    assert type(pscore[2]) == type(pscore[1]) == int 
    assert pscore[2] >= 0 
    assert 0. <= pscore[0] <= pscore[2] 

    # case: no elements, full control. 
    if pscore[2] == 0: return 1 

    risk = 1.0 - risk_aversion

    x = pscore[0] + (pscore[1] * risk)
    return round(x / pscore[2],5) 

"""
similar to the above function, except substitutes unknown values 
with the `mean_value`, based on a proportion mapped from `risk_aversion`. 
"""
def path_score_to_singleton_type_MS__FCTAR(pscore,mean_value,risk_aversion):
    assert 0. <= risk_aversion <= 1. 
    assert type(pscore[2]) == type(pscore[1]) == int 
    assert pscore[2] >= pscore[1] >= 0 
    assert 0. <= pscore[0]

    # case: no elements, no instability 
    if pscore[2] == 0: 
        return 0. 

    risk = 1.0 - risk_aversion
    return round(pscore[0] + (pscore[1] * risk * mean_value),5) 

# prediction function map 
DEFAULT_FALSE_CLAIM_PFUNCTION_MAP = {"control":path_score_to_singleton__FCTAR,\
    "instability":path_score_to_singleton_type_MS__FCTAR}

#--------------------------------------------------------------------------------------

class FCAgentTypeAR(FCAgent):

    def __init__(self,l_intrp:LabelInterpreterTypeCEE,prg,iv_update_func,iv_act_func,risk_aversion:float,\
        prediction_type:str,verbose:bool=False):
        assert 0. <= risk_aversion <= 1.0 
        assert prediction_type in DEFAULT_FALSE_CLAIM_PFUNCTION_MAP

        super().__init__(l_intrp,prg,iv_update_func,iv_act_func,verbose) 
        
        self.risk_aversion = risk_aversion
        self.ptype = prediction_type

        # integer label -> r in [0.,1.]
        self.e2control_map = dict() 

        # integer label -> cumulative instability 
        self.i2i_map = dict() 

        self.mean_known_instability = 0.0 
        self.i_count = 0 

    def knows_control(self,element): 
        return element in self.e2control_map

    def knows_instability(self,element): 
        return element in self.i2i_map

    """
    filter all elements in `e2control_map` and `i2i_map` that 
    are not in `retained`
    """
    def filter_elements(self,retained:set): 
        assert type(retained) == set 

        kc = set(self.e2control_map.keys()) - retained 
        ki = set(self.i2i_map.keys()) - retained 

        for k in kc: 
            del self.e2control_map[k] 
        
        for k in ki: 
            del self.i2i_map[k] 

        return 

    def add_info(self,M,info_type:str): 
        assert type(M) == dict 
        assert info_type in DEFAULT_FALSE_CLAIM_PFUNCTION_MAP

        D = self.e2control_map if info_type == "control" \
            else self.i2i_map
        D.update(M) 

    def add_ivec(self,V):
        assert type(V) == list or is_vector(V) 
        assert 0.0 <= np.min(V) <= np.max(V) <= 1.0 

        self.iv_queue.append((self.timestamp,deepcopy(V),deepcopy(V))) 

        self.i_count += 1 
        self.mean_known_instability = (self.mean_known_instability + \
            float(sum(V))) / self.i_count 
        return 

    """
    If `only_new_elements` is set to True, only considers column indices 
    that are multi-labels. 

    return:
    - [0] control|instability score (cumulative weights of known), 
      [1] number of unknown, 
      [2] number total. 
    """
    def predict_path_score(self,label,skew_vec,only_new_elements:bool): 
        
        def flter(v): 
            if only_new_elements and len(v) == 1: 
                return False 
            return True  
        P = self.l_intrp.label_to_s_path(label,deepcopy(skew_vec),skew_direction=1)
        M = self.l_intrp.path_to_lmap(P)

        num_elements = 0 
        unknowns = 0 
        c = 0. 

        for k,v in M.items():
            stat = flter(v) 
            if not stat: continue 
            q = self.element_to_value(v,self.ptype) 
            ##print("\t\t-- predicting {}: {}".format(k,q))
            num_elements += 1 

            if type(q) == type(None): 
                unknowns += 1 
                continue 
            c += q 
        
        return round(c,5),unknowns,num_elements  

    def condense_path_score(self,pscore):
        F = DEFAULT_FALSE_CLAIM_PFUNCTION_MAP[self.ptype] 
        if self.ptype == "control": 
            return F(pscore,self.risk_aversion)
        return F(pscore,self.mean_known_instability,self.risk_aversion)

    def element_to_value(self,element:set,ptype:str):  
        assert type(element) == set and len(element) > 0 
        assert ptype in DEFAULT_FALSE_CLAIM_PFUNCTION_MAP

        c = 0. 

        if ptype == "control": 
            D = self.e2control_map
            denominator = len(element) 
        else: 
            D = self.i2i_map
            denominator = 1

        for x in element: 
            if x not in D: return None 
            c += D[x] 
        return round(c / denominator,5) 


"""
The claimant agent in False Claim Type (A)ction-(R)elational. 

A claim, in False Claim Type AR, is a map of the form 
    label -> <sequence of elements (column index,index shift)>. 
All labels of the current `LabelInterpreterTypeCEE` are present in 
the map. 
""" 
class FCClaimantTypeAR(FCAgentTypeAR):

    def __init__(self,l_intrp:LabelInterpreterTypeCEE,prg,iv_update_func,iv_act_func,risk_aversion:float,\
        prediction_type:str,verbose:bool=False):

        super().__init__(l_intrp,prg,iv_update_func,iv_act_func,risk_aversion,prediction_type,verbose) 
        self.idn = "claimant"  
        self.pending_claim = None 

        self.s_path_cache = deque() 
        return 

    def pose_claim(self): 
        self.pending_claim = self.make_claim() 
        if self.verbose: 
            print("{} makes claim with {} of paths".format(self.idn,len(self.pending_claim)))
            print() 

        return self.pending_claim

    """
    return:
    - element -> skew vector; 
      skew vector a sequence of (column index, index shift). 
    """
    def make_claim(self): 
        M = {}
        for label in self.l_intrp.label_seq: 
            skew_vec = self.generate_s_path(label)
            M[label] = skew_vec
        return M 

    def generate_s_path(self,label): 
        self.s_path_cache.clear() 

        path_scores = [] 
        for _ in range(DEFAULT_FALSE_CLAIM_TYPE_AR_CLAIM_NUM_PATH_ATTEMPTS):
            q = self.generate_s_path_()
            q2 = self.predict_path_score(label,q,False)
            s = self.condense_path_score(q2)

            path_scores.append((q,s)) 

        path_scores = prg_seqsort_ties(path_scores,self.prg,vf=lambda x:x[1])
        self.s_path_cache = deque(path_scores) 
        index = 0 if self.ptype == "instability" else -1
        return path_scores[index][0] 

    #-------------------------------- methods used by agent to generate S-paths of 
    #-------------------------------- highest predicted control|lowest instability 

    def generate_s_path_(self): 
        l = len(self.l_intrp.label_seq)
        skew_vec = [] 
        for i in range(1,l-2):  
            index_skew = modulo_in_range(int(self.prg()),[1,l]) 
            skew_vec.append((i,index_skew)) 
        return skew_vec 

    #--------------------------------------------------------------------

"""
The subject agent in False Claim Type (A)ction-(R)elational. 

A claim, in False Claim Type AR, is a map of the form 
    label -> <sequence of elements (column index,index shift)>. 
All labels of the current `LabelInterpreterTypeCEE` are present in 
the map. 
""" 
class FCSubjectTypeAR(FCAgentTypeAR): 

    def __init__(self,l_intrp:LabelInterpreterTypeCEE,prg,iv_update_func,iv_act_func,risk_aversion:float,\
        prediction_type:str,verbose:bool=False):

        super().__init__(l_intrp,prg,iv_update_func,iv_act_func,risk_aversion,prediction_type,verbose) 
        self.idn = "subject" 

        # stores most recent boolean response to 
        # most recent claim from <FCClaimantTypeI> 
        self.accepts = None 

        # 1 for action, -1 for reaction 
        self.action_sequence = [] 
        # (action score, reaction score,?take risk?)
        self.current_prediction = None 
        return 

    def predict_R_effect(self,claim_map):
        assert type(claim_map) == dict 

        x = [0,0,0]
        for l,skew_vec in claim_map.items(): 
            q = self.predict_path_score(l,skew_vec,only_new_elements=True) 
            x[0] += q[0]
            x[1] += q[1]
            x[2] += q[2]
        return self.condense_path_score(tuple(x))

    def predict_A_effect(self,claim_map):
        unique_elements = [{l} for l in self.l_intrp.label_seq] 

        unique_elements2 = [] 
        for label,skew_vec in claim_map.items(): 
            skew_vec = claim_map[label] 
            P = self.l_intrp.label_to_s_path(label,deepcopy(skew_vec),skew_direction=1)
            M = self.l_intrp.path_to_lmap(P)

            for v in M.values(): 
                if v not in unique_elements: 
                    unique_elements2.append(v) 

        unique_elements2 = sorted(unique_elements2) 
        unique_elements.extend(unique_elements2)

        v = 0 
        num_unknown = 0 
        for element in unique_elements:
            v_ = self.element_to_value(element,self.ptype)

            if type(v_) == type(None): 
                num_unknown += 1 
                continue 
            v += v_ 

        x = (v,num_unknown,len(unique_elements))
        return self.condense_path_score(x)

    def respond_to_claim(self,claim_map:dict):
        assert type(claim_map) == dict 
        r = self.predict_R_effect(claim_map) 
        a = self.predict_A_effect(claim_map) 

        if self.verbose: 
            print("** subject prediction")
            print("reaction -> {}, action -> {}".format(r,a)) 

        d = prg_decimal(self.prg,[0.,1.])

        q = None 

        if self.ptype == "control":   
            q = -1 if r >= a else 1 
        else: 
            q = -1 if r < a else 1 

        if self.verbose: print("-- subject output of {}, risk aversion {}".format(d,self.risk_aversion))

        take_risk = bool(d >= self.risk_aversion) 
        # take risk, do the opposite 
        if take_risk: 
            if self.verbose: print("-- subject takes risk.")
            q = q * -1 
        else:
            if self.verbose: print("-- subject does not take risk.")

        self.action_sequence.append(q) 
        self.current_prediction = (a,r,take_risk) 
        return q 