from morebs2.numerical_generator import prg_to_LCG_stack,modulo_in_range
from operator import add,sub,mul

"""
Default method used by False* bots, in the event where a single PRNG is 
required to produce `k` PRNGs for `k` agents. 
"""
def DEFAULT_K_STACKED_LCGS(k,prg,op_seq = [add,sub,mul]):
    prng_seq = [] 
    for i in range(k): 
        x = modulo_in_range(int(prg()),[3,6])
        s = prg_to_LCG_stack(prg,x,op_seq)  
        prng_seq.append(s) 
    return prng_seq 