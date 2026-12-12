from falses.spec_repr import * 
from morebs2.numerical_generator import prg_to_LCG_stack
from operator import add,sub 
import unittest 

def PRNG_sample_EINSFUNF(): 
    prg = prg__LCG(14.52,53.2,-563.44,3449.65) 
    prg_seq = [] 
    for _ in range(5): 
        q0 = prg_to_LCG_stack(prg,5,[add,sub])
        prg_seq.append(q0) 
    return prg,prg_seq 

"""
py -m tests.test_spec_repr 
"""
class SpeculationReprTypeUSGFMMethods(unittest.TestCase):

    def test__SpeculationReprTypeUSGFM__generate_CNFMask__case_1(self): 
        prg,prg_seq = PRNG_sample_EINSFUNF() 
        M = SpeculationReprTypeUSGFM.generate_CNFMask(prg) 
        M.mask() 

        q = M.to_subgraph(True)

        Q = [] 
        for x in prg_seq: 
            M.prg = x 
            M.mask() 
            Q.append(M.to_subgraph(True)) 

        D = {} 
        for i in range(len(Q)-1): 
            for j in range(i + 1,len(Q)):
                mg0 = MicroGraph(Q[i])
                mg1 = MicroGraph(Q[j])

                q0 = mg0.sub_ve_score(mg1)
                q1 = mg1.sub_ve_score(mg0)
                D[(i,j)] = (q0,q1)

        assert D == {(0, 1): ((27, 130), (25, 140)), (0, 2): ((27, 136), (27, 138)), \
        (0, 3): ((24, 140), (24, 138)), (0, 4): ((27, 150), (26, 152)), \
        (1, 2): ((27, 134), (29, 126)), (1, 3): ((27, 150), (29, 138)), \
        (1, 4): ((24, 134), (25, 126)), (2, 3): ((26, 134), (26, 130)), \
        (2, 4): ((26, 132), (25, 132)), (3, 4): ((27, 128), (26, 132))}
        return 

    def test__SpeculationReprTypeUSGFM__generate_CNFFog__case_2(self): 

        prg,prg_seq = PRNG_sample_EINSFUNF() 
        F = SpeculationReprTypeUSGFM.generate_CNFFog(prg) 

        prg_seq = [] 
        for _ in range(5): 
            q0 = prg_to_LCG_stack(prg,5,[add,sub])
            prg_seq.append(q0) 

        Q = [] 
        for x in prg_seq: 
            F.prg = x 
            F.fog() 
            Q.append(F.G) 

        D = {} 
        for i in range(len(Q)-1): 
            for j in range(i + 1,len(Q)):
                mg0 = MicroGraph(Q[i])
                mg1 = MicroGraph(Q[j])

                q0 = mg0.sub_ve_score(mg1)
                q1 = mg1.sub_ve_score(mg0)
                print("** ",i,j)
                D[(i,j)] = (q0,q1)
        
        assert D == {(0, 1): ((5, 920), (0, 946)), \
            (0, 2): ((13, 910), (0, 862)), (0, 3): ((0, 896), (18, 996)), \
            (0, 4): ((29, 902), (0, 714)), (1, 2): ((8, 942), (0, 868)), \
            (1, 3): ((0, 924), (23, 998)), (1, 4): ((24, 930), (0, 716)), \
            (2, 3): ((0, 842), (31, 990)), (2, 4): ((16, 868), (0, 728)), \
            (3, 4): ((47, 1022), (0, 734))}, "got {}".format(D)

if __name__ == '__main__':
    unittest.main()