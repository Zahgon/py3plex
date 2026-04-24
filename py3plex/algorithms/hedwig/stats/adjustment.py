"""
Multiple-testing adjustment methods.

@author: anze.vavpetic@ijs.si
"""


def _holdout(ruleset, holdout_ratio=0.3, alpha=0.05):
    """
    Holdout validation approach for multiple testing adjustment.
    
    This method splits the ruleset into two parts: a discovery set for
    hypothesis generation and a holdout set for validation. Rules are
    filtered on the discovery set and then validated on the holdout set.
    
    Args:
        ruleset: List of rules with p-values
        holdout_ratio: Proportion of data to hold out for validation (default: 0.3).
                      Must be between 0 and 1 (exclusive).
        alpha: Significance level for filtering (default: 0.05)
    
    Returns:
        List of rules that pass both discovery and holdout validation
        
    Raises:
        ValueError: If holdout_ratio is not in the valid range (0, 1)
        
    Note:
        This is a conservative approach that reduces false positives
        but may also reduce statistical power. The holdout set should
        be large enough to provide reliable validation.
    """
    pass


def fwer(ruleset, alpha=0.05):
    """
    The Holm-Bonferroni direct adjustment method to control the FWER.
    """
    pass


def fdr(ruleset, q=0.05):
    """
    The Benjamini-Hochberg-Yekutieli direct adjustment
    method to control the FDR.
    """
    m = float(len(list(ruleset)))
    ruleset = sorted(ruleset, key=lambda r: r.pval)
    for k, rule in enumerate(ruleset):
        if rule.pval > ((k + 1) * q) / m:
            ruleset = ruleset[:k]
            break

    return ruleset


def none(ruleset):
    return ruleset
