from automatons.false_claim_s import * 
#from morebs2.numerical_generator import prg_to_prg__LCG_sequence__v2
import unittest

def FalseClaimTypeS__sample_FKFL(feedback_ratio,stype,verbose=False):
    prg = prg__LCG(14.52,53.2,-563.44,3449.65) 
    prg2 = prg__LCG(374.52,-653.2,-1563.44,5449.65) 
    prg4 = prg__LCG(3374.52,-157.2,-1563.44,11462.65) 

    return FalseClaimTypeS.generate_instance(prg,feedback_ratio,stype,\
            prg2,prg4,max_chain_length=DEFAULT_SPECCHAIN_MAX_CHAIN_LENGTH,\
            verbose=verbose)

###
"""
py -m tests.test_false_claim_s
""" 
class FalseClaimTypeSMethods(unittest.TestCase):

    """
    """ 
    def test__FalseClaimTypeS__next__case_1(self): 
        feedback_ratio = 0.5 
        stype = "mask" 

        F = FalseClaimTypeS__sample_FKFL(feedback_ratio,stype) 

        for _ in range(50): 
            next(F) 

        assert F.score() == ([48.5852, 74], 608, 704)
        return 

    def test__FalseClaimTypeS__next__case_2(self): 
        feedback_ratio = 0.5 
        stype = "mask" 

        F = FalseClaimTypeS__sample_FKFL(feedback_ratio,stype) 

        F.S.prg = deepcopy(F.C.spec_prng())

        for _ in range(50): 
            next(F) 

        assert F.score() == ([0.0, 137], 0, 0), "got {}".format(F.score())
        return 

    """
    """ 
    def test__FalseClaimTypeS__next__case_3(self): 
        feedback_ratio = 0.0
        stype = "mask" 

        F = FalseClaimTypeS__sample_FKFL(feedback_ratio,stype) 

        for _ in range(50): 
            next(F) 

        assert F.score() == ([53.27541, 81], 620, 693), "got {}".format(F.score())
        return 

    """
    """ 
    def test__FalseClaimTypeS__next__case_4(self): 
        feedback_ratio = 0.5
        stype = "fog" 

        F = FalseClaimTypeS__sample_FKFL(feedback_ratio,stype) 

        for _ in range(50): 
            next(F) 

        assert F.score() == ([34.52558, 41], 1858, 2010), "got {}".format(F.score())
        return 

if __name__ == '__main__':
    unittest.main()