from falses.spec_chain import * 
#from morebs2.numerical_generator import prg_to_LCG_stack
#from operator import add,sub 
import unittest 

"""
py -m tests.test_spec_chain
"""
class SpeculationReprTypeUSGFMMethods(unittest.TestCase):

    def test__SpeculationReprTypeUSGFM__generate_CNFMask__case_1(self): 

        prg = prg__LCG(14.52,53.2,-563.44,3449.65) 
        prg2 = prg__LCG(374.52,-653.2,-1563.44,5449.65) 
        S = SpeculationReprTypeUSGFM.generate_CNFFog(prg) 

        prg3 = deepcopy(prg)
        S = SpeculationChainTypeUSGFM(S,prg,prg2) 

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

    def test__SpeculationReprTypeUSGFM__generate_CNFMask__case_2(self): 

        prg = prg__LCG(2774.52,-213.2,-563.44,3449.65) 
        prg2 = prg__LCG(1374.52,3653.2,-1563.44,4449.65) 
        S = SpeculationReprTypeUSGFM.generate_CNFFog(prg) 

        prg3 = deepcopy(prg)
        S = SpeculationChainTypeUSGFM(S,prg,prg2) 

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

if __name__ == '__main__':
    unittest.main()