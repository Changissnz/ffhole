# ffhole
## (f)alse (f)eedback hole

## What is False Feedback Hole? 

A series of algorithms that model the means and effects of false feedbacks. 

## Characteristic of Code Infrastructure 

All of these false feedback algorithms rely on pseudo-random number generators (PRNG) for agent 
operation. As per the design of these bots, the searches for an agent role's best solution 
can be done through a constrained brute-force approach. Search process iterates through 
a sequence of PRNGs, collecting the score for agent performance after every processing. 

This characteristic is identical to the bots found in project `xFS`. See these links for 
more information: 
- [the Github link](https://github.com/changissnz/xfs) and/or  
- the [PyPI link](https://pypi.org/project/xFS-bots/)

These bots can certainly be modified and extended to be more amenable for machine-learning 
purposes. But the application for problems such as in `ffhole` and `xFS` would have to be 
found first, obviously. Also, there are the questions of "human interest" and "capital allocation", 
which actually are the last things the hard science behind scientific software would elucidate 
on; a large language model, on the other hand, can offer plenty of opinions on these two 
topics. 

## Series 

- [tested] False Entry  
- [tested] False Incompetency  
- [tested] False Question  
    - [tested] Type DD: Delay and Divert  
    - [tested] Type SP: Secret Preservation  
- [tested] False Claim 
    - [tested] Type I: Interpretive 
    - [tested] Type AR: Action-Relational 
    - [tested] Type S: Speculative 
- [pending] False Support 

## Demonstrating the Problems 

See folder `lab_info` for results from PRNG solution searches on these problems. 

### [!] NOTE: 

There seems to be a low-level issue with the Python programming 
language. The function `deepcopy` does not properly copy more 
advanced classes. This limitation means that PRNGs more complex 
than the typical linear congruential generator cannot be copied. 
And PRNGs are used by each of these bots. Therefore, when the 
"SimulationSolutionSearch" iterates through each of the PRNGs 
to test in the bot, the bot copy may not be the original. Instead, 
the bot copy would be the original AFTER some arbitrary number of 
iterations. 

These bots, in and of themselves, seem to be deterministic by 
preliminary testing, so far. However, the "SimulationSolutionSearch" 
yields inconsistent results because of the Python `deepcopy` 
limitation described. 