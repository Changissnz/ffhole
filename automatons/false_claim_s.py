from .false_claim_agents_s import * 
from morebs2.numerical_generator import merge_two_prgs,prg_decimal
from operator import add 

"""
False Claim Type (S)peculation. 

The unit of speculation is a <SpeculationReprTypeUSGFM>. Speculation processes 
are operated by a <SpeculationChainTypeUSGFM>. 

At every timestamp, a <SpeculationReprTypeUSGFM> S' is processed. The speculation 
computed by the <FCAgentTypeS> is compared with the internal speculation output 
(the actual). 

        ** Representation of Speculation ** 
        ------------------------------------
See file<falses.spec_repr> for more information. 

There are two types of speculation formats, "fog" and "mask". The <SpeculationChainTypeUSGFM> 
`C` operates using exactly one of these formats, throughout the duration of this bot. 

The basis path P for `S` is first speculated on, for  two graphs G_a, G_s that each 
contains P. Graph G_s is the speculation by the subject, and G_a is the speculation that 
is the actual.

For a speculation G, every node n of P is associated with a subgraph g_n. Subgraph g_n contains 
node n. 

--------------------------------------------------------------------------
        ** Comparing Subject's Speculation with the Actual ** 
        -----------------------------------------------------
Given two speculations G_a,G_s, every node n of P has the two subgraphs g_na,g_ns compared by 
this procedure:
-- division by falsity:
- If node has falsity of 0 (false negative), then the path decomposition of G_a is the only 
  consideration, and added to the queue `C.squeue0` for direct processing. 
- If node has falsity of 2 (false positive), then likewise in the case of falsity 0, except 
  the path decomposition is of G_s and the queue is `C.squeue2`. 
- Direct processing adds the path lengths of the path decomposition into the score variable<fpos> 
  or variable<fneg>.  
- If a node is marked by a falsity of 1, it is not a false positive or false negative node. 
  The description of direct comparison between G_a and G_s is below.

    ** Direct comparison 
    --------------------
- `C` computes path decompositions D_a,D_s of G_a and G_s by a deterministic process. If G_a == G_s, 
  then the path decomposition results in the same paths for both. 
- The path sequences D_a and D_s are compared, index by index up until l := min(|D_a|,|D_s|). 
    - for paths p_a,p_s, 
        - the false positive nodes w_p are (nodeset(p_s) - nodeset(p_a)) and the false 
        negative nodes w_n are (nodeset(p_a) - nodeset(p_s)). 
        - the false positive paths are those paths of D_a[l:] (if |D_a| > |D_s|), 
        - XOR the false negative paths are D_s[l:] otherwise. 
    - the inaccuracy of speculation on node n is then:     
        (|w_p| + |w_n|) / (|nodeset(p_a| + |nodeset(p_s)|). 

A map M is produced through computing the comparison between G_a and G_s, 
    M: n of P -> [0] D_s,
                 [1] (W_p,W_n) [corresponding sequence of false positive/negative nodes],
                 [2] false positive paths, 
                 [3] false negative paths, 
                 [4] associated label (a node from the starting basis path of `S`) of n, 
                 [5] falsity (0|1|2) of n. 

    ** Subject's Decision-Making ** 
    -------------------------------
There are two categories of decision-making subject conducts. 
- speculation: producing the subgraphs for every node of a basis path in a 
    <SpeculationReprTypeUSGFM>. 
- selecting the elements of M, the comparative map of speculation vs. actual, 
  based on non-null information given to the subject. If element k of M is 
  selected, then the values of M[k] are used for new <SpeculationReprTypeUSGFM> 
  instances. Specifically, if the path decomposition of M[k] is D_k, then 
  |D_k| <SpeculationReprTypeUSGFM> instances are produced, each i'th speculation 
  process having their basis path nodes marked by falsity of 0|1|2, via the 
  corresponding i'th false positive and false negative nodes.These <SpeculationReprTypeUSGFM> 
  instances are added to the end of speculation chain, and will eventually be processed or 
  discarded (if maximum queue capacity is to be trimmed down), through the calling of method<__next__>.
NOTE: the probability that automaton passes non-null information for an element k of D 
      to subject is `feedback_ratio`. If null information is given for k, subject 
      accepts it, by default. Otherwise, it accepts it only if the false negative 
      score is greater than the false positive score. By the metrics of this bot, 
      false positives penalize the subject and false negatives are gains for the 
      subject. 
""" 
class FalseClaimTypeS:

    def __init__(self,C:SpeculationChainTypeUSGFM,S:FCAgentTypeS,feedback_ratio:float):
        assert type(C) == SpeculationChainTypeUSGFM
        assert type(S) == FCAgentTypeS 
        assert 0. <= feedback_ratio <= 1.
        self.C = C 
        self.S = S 
        self.feedback_ratio = feedback_ratio
        return 

    def __next__(self): 
        if self.C.fin_stat: 
            return 

        D = self.S.process_spec(self.C) 
        prg = merge_two_prgs(self.C.spec_prng(),self.S.prg,add) 

        nodeseq = prg_seqsort(sorted(D.keys()),prg) 

        for k in nodeseq: 
            x = prg_decimal(prg,[0.,1.]) 

            score = None 
            if x < self.feedback_ratio: 
                score = self.C.score_of_spec_node(k,is_total_score=False)  
            stat = self.S.accept_spec_node(k,score)

            if stat[1]: 
                self.C.add_spec_to_queue(stat[0])

        self.S.update_score(self.C)

    """
    sets PRNG for `S`
    """
    def set_prg(self,prg):
        assert type(prg) in {MethodType,FunctionType} 
        self.S.prg = prg 
        return 

    def score(self): 
        return self.S.score 

    @staticmethod 
    def generate_instance(agent_prg,feedback_ratio,stype:str,\
        spec_prg,chain_prg,max_chain_length=DEFAULT_SPECCHAIN_MAX_CHAIN_LENGTH,\
        verbose=False):

        A = FCAgentTypeS(agent_prg) 
        C = SpeculationChainTypeUSGFM.generate_instance(stype,spec_prg,chain_prg,max_chain_length,\
            verbose) 
        return FalseClaimTypeS(C,A,feedback_ratio)
