from .sample_cases import * 

###
"""
py -m tests.test_false_claim_agents_ar 
""" 
class FCAgentTypeARMethods(unittest.TestCase):

    """
    @ timestamp 0 
    """
    def test__FCClaimantTypeAR__generate_s_path(self): 
        # case: instability measure, choose min 
        F = sample_FalseClaimTypeAR_GULICK()

        C = F.claimant
        q = C.generate_s_path(3)

        assert C.s_path_cache == deque([\
            ([(1, 1), (2, 4), (3, 4), (4, 5)], 0.0), \
            ([(1, 4), (2, 2), (3, 4), (4, 6)], 0.0), \
            ([(1, 2), (2, 3), (3, 6), (4, 4)], 0.0), \
            ([(1, 6), (2, 6), (3, 5), (4, 1)], 0.0)])

        assert q == C.s_path_cache[0][0] 

        # case: control measure, choose max 
        F2 = sample_FalseClaimTypeAR_GULICK(claimant_rnp=(0.5,"control")) 

        C2 = F2.claimant
        q2 = C2.generate_s_path(3)

        X = [([(1, 1), (2, 4), (3, 4), (4, 5)], 0.44971), \
            ([(1, 6), (2, 6), (3, 5), (4, 1)], 0.45284), \
            ([(1, 2), (2, 3), (3, 6), (4, 4)], 0.5), \
            ([(1, 4), (2, 2), (3, 4), (4, 6)], 0.5)]

        for (c,x) in zip(C2.s_path_cache,X): 
            c_ = (c[0],round(c[1],5))
            assert c_ == x 

        assert q2 == C2.s_path_cache[-1][0] 

    """
    after 2 timestamps
    """
    def test__FCClaimantTypeAR__generate_s_path__case2(self): 
        # case: instability measure, choose min 
        F = sample_FalseClaimTypeAR_GULICK()
        F.set_verbosity(0) 
        next(F),next(F) 

        C = F.claimant
        q = C.generate_s_path(3)
        assert q == C.s_path_cache[0][0] 

        # case: control measure, choose max 
        F2 = sample_FalseClaimTypeAR_GULICK(claimant_rnp=(0.5,"control")) 
        F2.set_verbosity(0) 
        next(F2),next(F2) 

        C2 = F2.claimant
        q2 = C2.generate_s_path(3)
        assert q2 == C2.s_path_cache[-1][0] 

    def test__FCSubjectTypeAR__predict_path_score(self): 
        F = sample_FalseClaimTypeAR_GULICK()

        # generate a claim 
        C_m = F.claimant.pose_claim() 
        S = F.subject 

        dx = dict() 
        for label,skew_vec in C_m.items(): 
            q = S.predict_path_score(label,skew_vec,only_new_elements=False)
            dx[label] = q 

        assert dx == {0: (0.0, 4, 7), 1: (0.0, 4, 7), 2: (0.0, 6, 7), 3: (0.0, 7, 7), \
            4: (0.0, 6, 7), 5: (0.0, 4, 7), 6: (0.0, 4, 7)}
        return

if __name__ == '__main__':
    unittest.main()