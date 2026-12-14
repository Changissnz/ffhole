from falses.spec_chain import * 
from morebs2.numerical_generator import merge_two_prgs
from operator import add 
import unittest 

"""
py -m tests.test_spec_chain
"""
class SpeculationChainTypeUSGFMMethods(unittest.TestCase):

    """
    Case of CNF Fog. 

    Comparison between different PRNGs.
    """
    def test__SpeculationChainTypeUSGFM__exec__case_1(self): 

        prg = prg__LCG(14.52,53.2,-563.44,3449.65) 
        prg2 = prg__LCG(374.52,-653.2,-1563.44,5449.65) 
        S = SpeculationReprTypeUSGFM.generate_CNFFog(prg) 

        S = SpeculationChainTypeUSGFM(S,prg,prg2,verbose=False) 

        D = S.exec(prg2)
        scores = {}
        for k in D.keys():
            q = S.score_of_spec_node(k)
            scores[k] = q 

        assert scores == {0: (5, 13), 1: (61, 30), \
        2: (35, 18), 3: (31, 7), 4: (15, 1), \
        5: (42, 1), 6: (45, 1), 7: (35, 14), \
        8: (46, 16), 9: (41, 6), 10: (24, 31), \
        11: (42, 5), 12: (19, 13), 13: (19, 1), \
        14: (20, 4), 15: (40, 1), 16: (47, 14), \
        17: (22, 1), 18: (27, 1), 19: (31, 21), \
        20: (65, 24), 21: (23, 5), 22: (45, 1), \
        23: (35, 11)}

    """
    Case of CNF Fog. 

    Comparison between identical PRNGs.
    """
    def test__SpeculationChainTypeUSGFM__exec__case_2(self): 

        prg = prg__LCG(2774.52,-213.2,-563.44,3449.65) 
        prg2 = prg__LCG(1374.52,3653.2,-1563.44,4449.65) 
        S = SpeculationReprTypeUSGFM.generate_CNFFog(prg) 

        prg3 = deepcopy(prg)
        S = SpeculationChainTypeUSGFM(S,prg,prg2,verbose=False) 

        D = S.exec(prg3)
        scores = {}
        for k in D.keys():
            q = S.score_of_spec_node(k)
            scores[k] = q 

        assert scores == {0: (0, 0), 1: (0, 0), 2: (0, 0), \
            3: (0, 0), 4: (0, 0), 5: (0, 0), 6: (0, 0), \
            7: (0, 0), 8: (0, 0), 9: (0, 0), 10: (0, 0), \
            11: (0, 0), 12: (0, 0), 13: (0, 0), 14: (0, 0), \
            15: (0, 0)}, "got {}".format(scores)

    """
    Case of CNF Mask. 

    Comparison between identical PRNGs.
    """
    def test__SpeculationChainTypeUSGFM__exec__case_3(self): 

        prg = prg__LCG(14.52,53.2,-563.44,3449.65) 
        prg2 = prg__LCG(374.52,-653.2,-1563.44,5449.65) 
        S = SpeculationReprTypeUSGFM.generate_CNFMask(prg) 

        prg3 = deepcopy(prg) 
        S = SpeculationChainTypeUSGFM(S,prg,prg2,verbose=False) 

        D = S.exec(prg3)
        scores = {}
        for k in D.keys():
            q = S.score_of_spec_node(k)
            scores[k] = q 

        assert scores == {0: (0, 0), 1: (0, 0), 2: (0, 0), \
            3: (0, 0), 4: (0, 0), 5: (0, 0), 6: (0, 0), \
            7: (0, 0), 8: (0, 0), 9: (0, 0), 10: (0, 0), \
            11: (0, 0), 12: (0, 0), 13: (0, 0), 14: (0, 0), \
            15: (0, 0), 16: (0, 0), 17: (0, 0), 18: (0, 0), \
            19: (0, 0), 20: (0, 0), 21: (0, 0), 22: (0, 0), \
            23: (0, 0), 24: (0, 0), 25: (0, 0), 26: (0, 0), \
            27: (0, 0), 28: (0, 0), 29: (0, 0), 30: (0, 0), \
            31: (0, 0), 32: (0, 0), 33: (0, 0), 34: (0, 0), \
            35: (0, 0), 36: (0, 0), 37: (0, 0), 38: (0, 0), \
            39: (0, 0), 40: (0, 0), 41: (0, 0), 42: (0, 0), \
            43: (0, 0), 44: (0, 0), 45: (0, 0), 46: (0, 0), \
            47: (0, 0), 48: (0, 0), 49: (0, 0), 50: (0, 0), \
            51: (0, 0), 52: (0, 0)}, "got {}".format(scores)

    """
    Case of CNF Fog. 

    Comparison between different PRNGs.
    """
    def test__SpeculationChainTypeUSGFM__exec__case_4(self): 

        prg = prg__LCG(14.52,53.2,-563.44,3449.65) 
        prg2 = prg__LCG(374.52,-653.2,-1563.44,5449.65) 
        S = SpeculationReprTypeUSGFM.generate_CNFMask(prg) 

        prg3 = merge_two_prgs(deepcopy(prg),deepcopy(prg2),add)
        S = SpeculationChainTypeUSGFM(S,prg,prg2,verbose=False) 

        D = S.exec(prg3)
        scores = {}
        for k in D.keys():
            q = S.score_of_spec_node(k)
            scores[k] = q 

        assert scores == {0: (2, 2), 1: (0, 0), 2: (0, 0), 3: (4, 1), \
            4: (1, 1), 5: (0, 0), 6: (1, 1), 7: (2, 2), 8: (0, 0), \
            9: (0, 0), 10: (0, 0), 11: (0, 0), 12: (2, 2), 13: (2, 2), \
            14: (0, 0), 15: (0, 0), 16: (0, 0), 17: (0, 0), 18: (0, 0), \
            19: (0, 0), 20: (0, 0), 21: (0, 0), 22: (0, 0), 23: (0, 0), \
            24: (0, 0), 25: (0, 0), 26: (0, 0), 27: (1, 1), 28: (0, 0), \
            29: (1, 1), 30: (1, 1), 31: (1, 1), 32: (0, 0), 33: (0, 0), \
            34: (2, 1), 35: (2, 2), 36: (1, 1), 37: (0, 0), 38: (0, 0), \
            39: (1, 1), 40: (3, 2), 41: (1, 1), 42: (1, 1), 43: (0, 0), \
            44: (1, 1), 45: (0, 0), 46: (0, 0), 47: (0, 0), 48: (1, 1), \
            49: (0, 0), 50: (0, 0), 51: (0, 0), 52: (3, 2)}, "got {}".format(scores)

if __name__ == '__main__':
    unittest.main()