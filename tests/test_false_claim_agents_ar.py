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
        return 
        # case: instability measure, choose min 
        F = sample_FalseClaimTypeAR_GULICK()
        F.set_verbosity(0) 

        C = F.claimant
        q = C.generate_s_path(3)

        assert C.s_path_cache == deque([\
            ([(1, 4), (2, 3), (3, 3), (4, 4)], 0.57456), \
            ([(1, 3), (2, 1), (3, 2), (4, 1)], 1.2932), \
            ([(1, 5), (2, 2), (3, 3), (4, 2)], 2.5417), \
            ([(1, 1), (2, 4), (3, 5), (4, 1)], 4.41034)]), "got {}".format(C.s_path_cache)

        assert q == C.s_path_cache[0][0] 

        # case: control measure, choose max 
        F2 = sample_FalseClaimTypeAR_GULICK(claimant_rnp=(0.5,"control")) 
        F2.set_verbosity(0) 

        C2 = F2.claimant
        q2 = C2.generate_s_path(3)

        assert C2.s_path_cache == deque([([(1, 4), (2, 3), (3, 3), (4, 4)], 0.40867), \
            ([(1, 5), (2, 2), (3, 3), (4, 2)], 0.43317), \
            ([(1, 1), (2, 4), (3, 5), (4, 1)], 0.43317), \
            ([(1, 3), (2, 1), (3, 2), (4, 1)], 0.43317)]), "got {}".format(C2.s_path_cache)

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
        return 

        # subcase: first timestamp 
        F = sample_FalseClaimTypeAR_GULICK()
        F.set_verbosity(0) 

        C_m = F.claimant.pose_claim() 
        S = F.subject 

        dx = dict() 
        for label,skew_vec in C_m.items(): 
            q = S.predict_path_score(label,skew_vec,only_new_elements=False)
            dx[label] = q 

        assert dx == {0: (0.08144, 5, 7), 1: (0.14474, 4, 7), 2: (0.35918, 5, 7),\
            3: (0.08144, 5, 7), 4: (0.11628, 5, 7), 5: (0.0, 7, 7), 6: (0.59362, 4, 7)}, \
            "got {}".format(dx) 

        # subcase: after three timestamps 
        F2 = sample_FalseClaimTypeAR_GULICK(claimant_info_ratio=0.5,subject_info_ratio=0.5,\
            claimant_rnp=(0.0,"instability"),subject_rnp=(0.5,"instability"))
        F2.set_verbosity(0) 

        next(F2),next(F2),next(F2)

        C_m2 = F2.claimant.pose_claim() 
        S2 = F2.subject 

        dx2 = dict() 
        for label,skew_vec in C_m2.items(): 
            q = S2.predict_path_score(label,skew_vec,only_new_elements=False)
            dx2[label] = q 

        assert dx2 == {3: (17.26327, 2, 9), 4: (64.5441, 2, 9), \
            6: (113.66288, 0, 9), 7: (93.87386, 2, 9), \
            10: (11.20156, 6, 9), 14: (65.62106, 2, 9), \
            16: (81.56678, 2, 9), 18: (58.16157, 4, 9), \
            19: (45.0452, 5, 9)}, "got {}".format(dx2) 
        return

    def test__FCSubjectTypeAR__respond_to_claim__case_1(self):
        return 
        # subcase 1  
        F = sample_FalseClaimTypeAR_GULICK()
        F.set_verbosity(0) 

        for _ in range(5): 
            next(F) 

        S = F.subject 

        p = S.current_prediction
        assert p == (237.0888, 500.41494, True)
        assert S.action_sequence[-1] == -1 

        # subcase 2 
        F2 = sample_FalseClaimTypeAR_GULICK(subject_rnp=(1.0,"control")) 
        F2.set_verbosity(0) 

        for _ in range(5): 
            next(F2) 
        S2 = F2.subject 

        p2 = S2.current_prediction
        assert p2 == (0.44007, 0.36013, False)
        assert S2.action_sequence[-1] == 1 

        assert round(S2.mean_known_instability,5) == 0.00391, "got {}".format(S2.mean_known_instability)

if __name__ == '__main__':
    unittest.main()