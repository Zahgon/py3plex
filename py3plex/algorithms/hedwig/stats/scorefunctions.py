"""
Score function definitions.

@author: anze.vavpetic@ijs.si
"""

from math import sqrt


def z_score(rule):
    pass


def t_score(rule):
    pass


def enrichment_score(rule):
    # The enrichment score of a rule covering all examples is 1
    pass


def wracc(rule):
    pass


def precision(rule):
    nX = rule.coverage
    nXY = rule.distribution[rule.target]
    if nX:
        return nXY / float(nX)
    else:
        return 0


def chisq(rule):
    pass


def lift(rule):
    nX = float(rule.coverage)
    N = float(len(rule.kb.examples))
    nXY = rule.distribution[rule.target]
    nY = rule.kb.distribution[rule.target]

    if nX != 0 and N != 0:
        return (nXY / nX) / (nY / N)
    else:
        return 0


def leverage(rule):
    pass


def kaplan_meier_AUC(rule):
    pass


# Bounds of interest for each score function
# A rule is interesting if its score is in (A, B] as defined below.
_bounds = {
    z_score: (0, float("inf")),
    t_score: (0, float("inf")),
    kaplan_meier_AUC: (0, float("inf")),
    enrichment_score: (-float("inf"), 1),
    wracc: (0, 1),
    precision: (0, 1),
    chisq: (0, float("inf")),
    lift: (1, float("inf")),
    leverage: (0, 1),
}


def interesting(rule):
    """
    Checks if a given rule is interesting for the given score function
    """
    score_fun = rule.kb.score_fun
    filtered_bounds = _bounds[score_fun][0] < rule.score <= _bounds[score_fun][1]
    return filtered_bounds
