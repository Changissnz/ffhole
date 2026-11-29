from .sample_cases import * 

###
"""
py -m tests.test_false_claim_ar 
""" 
class FalseClaimTypeARMethods(unittest.TestCase):

    """
    demonstrates subject's knowledge of element qualities over the 
    course of bot iterations. 

    Info ratio set to default=(0.5,0.5).
    """
    def test__FalseClaimTypeAR__next__case1(self): 
        F = sample_FalseClaimTypeAR_GULICK()
        F.set_verbosity(0) 

        for _ in range(15): 
            next(F) 

        s15 = F.agent_scores()
        assert s15 == (53.43569, 2.40684), "got {}".format(s15) 

        assert sorted(F.I.current_elements()) == \
            [96, 103, 111, 119, 122, 134, 136, 138, 139, 140,\
            141, 142, 143], "got {}".format(sorted(F.I.current_elements()))

        assert sorted(F.subject.i2i_map.keys())  == \
            [96, 103, 111, 119, 122, 134, 138, 139, 141,\
            142, 143], "got {}".format(sorted(F.subject.i2i_map.keys())) 

        assert sorted(F.subject.e2control_map.keys())  == \
            [96, 103, 111, 119, 122, 134, 136, 139, 140, 142], \
            "got {}".format(sorted(F.subject.e2control_map.keys())) 

        for _ in range(5): 
            next(F) 

        assert sorted(F.I.current_elements()) == \
            [149, 170, 189, 206, 210, 211, 214], "got {}".format(sorted(F.I.current_elements()))

        assert sorted(F.subject.i2i_map.keys())  == \
            [149, 170, 189, 206, 210, 211, 214], "got {}".format(sorted(F.subject.i2i_map.keys())) 

        assert sorted(F.subject.e2control_map.keys())  == \
            [149, 170, 189, 206, 211, 214], \
            "got {}".format(sorted(F.subject.e2control_map.keys())) 
        return 

    """
    demonstrates claimant's and subject's knowledge of element qualities over the 
    course of bot iterations. 

    Info ratio set to (0.25,0.25).
    """
    def test__FalseClaimTypeAR__next__case2(self): 
        F = sample_FalseClaimTypeAR_GULICK(claimant_info_ratio=0.25,subject_info_ratio=0.25)
        F.set_verbosity(0) 

        for _ in range(15): 
            next(F) 

        s15 = F.agent_scores()
        assert s15 == (40.20068, 2.40684), "got {}".format(s15) 

        assert sorted(F.I.current_elements()) == \
            [72, 108, 112, 113, 117, 118, 119, 120,\
            121, 122, 123, 124, 125, 126], "got {}".format(sorted(F.I.current_elements()))

        assert sorted(F.subject.i2i_map.keys())  == \
            [72, 108, 112, 117, 120, 123, 124], "got {}".format(sorted(F.subject.i2i_map.keys())) 

        assert sorted(F.subject.e2control_map.keys())  == \
            [72, 108, 118, 120, 122, 124, 125], \
            "got {}".format(sorted(F.subject.e2control_map.keys())) 

        assert sorted(F.claimant.i2i_map.keys())  == \
            [108, 112, 113, 117, 118, 120, 124, 125], "got {}".format(sorted(F.claimant.i2i_map.keys())) 

        assert sorted(F.claimant.e2control_map.keys())  == \
            [72, 108, 112, 117, 120, 121, 122, 124], \
            "got {}".format(sorted(F.claimant.e2control_map.keys())) 
        return 

    """
    demonstrates difference in accumulated instability, from using different prediction type, 
    "control" instead of "instability". 
    """
    def test__FalseClaimTypeAR__next__case3(self): 
        F = sample_FalseClaimTypeAR_GULICK(claimant_info_ratio=0.25,subject_info_ratio=0.25,\
            claimant_rnp=(0.5,"control"),subject_rnp=(0.5,"control"))
        F.set_verbosity(0) 

        for _ in range(15): 
            next(F) 

        s15 = F.agent_scores()
        assert s15 == (24.65715, 3.77488), "got {}".format(s15) 

if __name__ == '__main__':
    unittest.main()