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
        F = sample_FalseClaimTypeAR_GULICK(do_limit_elements=True)
        F.set_verbosity(0) 

        for _ in range(15): 
            next(F) 

        s15 = F.agent_scores()
        assert s15 ==  (104.1654, 2.40684), "got {}".format(s15) 

        assert sorted(F.I.current_elements()) == \
            [194, 200, 204, 230, 234, 235, 240, 243, 247], "got {}".format(sorted(F.I.current_elements()))

        assert sorted(F.subject.i2i_map.keys())  == \
            [194, 200, 204, 235, 243], "got {}".format(sorted(F.subject.i2i_map.keys())) 

        assert sorted(F.subject.e2control_map.keys())  == \
            [194, 200, 204, 230, 234, 240, 247], \
            "got {}".format(sorted(F.subject.e2control_map.keys())) 

        for _ in range(5): 
            next(F) 

        assert sorted(F.I.current_elements()) == \
            [290, 292, 295, 312, 321, 323, 324], "got {}".format(sorted(F.I.current_elements()))

        assert sorted(F.subject.i2i_map.keys())  == \
            [290, 292, 295, 312, 323], "got {}".format(sorted(F.subject.i2i_map.keys())) 

        assert sorted(F.subject.e2control_map.keys())  == \
            [290, 292, 295, 312, 321, 324], \
            "got {}".format(sorted(F.subject.e2control_map.keys())) 
        return 

    """
    demonstrates claimant's and subject's knowledge of element qualities over the 
    course of bot iterations. 

    Info ratio set to (0.25,0.25).
    """
    def test__FalseClaimTypeAR__next__case2(self): 
        F = sample_FalseClaimTypeAR_GULICK(claimant_info_ratio=0.25,subject_info_ratio=0.25,\
            do_limit_elements=True)
        F.set_verbosity(0) 

        for _ in range(15): 
            next(F) 

        s15 = F.agent_scores()
        assert s15 == (66.85085, 2.40684), "got {}".format(s15) 

        assert sorted(F.I.current_elements()) == \
            [135, 205, 223, 224, 226, 227, 229, 230, 231], "got {}".format(sorted(F.I.current_elements()))

        assert sorted(F.subject.i2i_map.keys())  == \
             [135, 205, 223, 226, 227, 231], "got {}".format(sorted(F.subject.i2i_map.keys())) 

        assert sorted(F.subject.e2control_map.keys())  == \
            [135, 223, 227], \
            "got {}".format(sorted(F.subject.e2control_map.keys())) 

        assert sorted(F.claimant.i2i_map.keys())  == \
            [135, 223, 224, 230], "got {}".format(sorted(F.claimant.i2i_map.keys())) 

        assert sorted(F.claimant.e2control_map.keys())  == \
             [135, 205, 226, 227, 230], \
            "got {}".format(sorted(F.claimant.e2control_map.keys())) 
        return 

    """
    demonstrates difference in accumulated instability, from using different prediction type, 
    "control" instead of "instability". 
    """
    def test__FalseClaimTypeAR__next__case3(self): 
        F = sample_FalseClaimTypeAR_GULICK(claimant_info_ratio=0.25,subject_info_ratio=0.25,\
            claimant_rnp=(0.5,"control"),subject_rnp=(0.5,"control"),do_limit_elements=True)
        F.set_verbosity(0) 

        for _ in range(15): 
            next(F) 

        s15 = F.agent_scores()
        assert s15 == (24.65715, 3.77488), "got {}".format(s15) 

if __name__ == '__main__':
    unittest.main()