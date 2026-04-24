"""Result containers for counterfactual analysis.

This module provides structured result containers for counterfactual
queries, with human-friendly reporting interfaces.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import pandas as pd


@dataclass
class CounterfactualResult:
    """Result of a counterfactual analysis.
    
    Attributes:
        baseline: QueryResult from the original network
        counterfactuals: List of QueryResult from modified networks
        summary: DataFrame with aggregated statistics across runs
        meta: Metadata dictionary with provenance information
    """
    baseline: Any  # QueryResult
    counterfactuals: List[Any]  # List[QueryResult]
    summary: pd.DataFrame
    meta: Dict[str, Any]
    
    def to_report(self) -> "RobustnessReport":
        """Convert to a RobustnessReport for human-friendly display.
        
        Returns:
            RobustnessReport wrapping this result
        """
        pass


class RobustnessReport:
    """Human-friendly wrapper for counterfactual results.
    
    This class provides intuitive methods for exploring robustness
    without requiring deep knowledge of the underlying data structures.
    """
    
    def __init__(self, result: CounterfactualResult):
        """Initialize report from a CounterfactualResult.
        
        Args:
            result: CounterfactualResult to wrap
        """
        self.result = result
        self._summary_cache = None
    
    def show(self, top_n: int = 20, precision: int = 4) -> None:
        """Display a human-readable summary of robustness.
        
        Args:
            top_n: Number of top items to display
            precision: Decimal places for floating point values
        """
        print("=" * 70)
        print("ROBUSTNESS REPORT")
        print("=" * 70)
        
        # Show provenance
        prov = self.result.meta.get("provenance", {})
        print(f"\nIntervention: {prov.get('intervention_type', 'unknown')}")
        print(f"Repeats: {prov.get('repeats', 0)}")
        print(f"Seed: {prov.get('seed', 'none')}")
        
        # Show summary statistics
        print(f"\nBaseline network:")
        baseline_info = prov.get("baseline_network", {})
        print(f"  Nodes: {baseline_info.get('n_nodes', '?')}")
        print(f"  Edges: {baseline_info.get('n_edges', '?')}")
        print(f"  Layers: {baseline_info.get('n_layers', '?')}")
        
        # Show metric stability
        print(f"\n{'-' * 70}")
        print("METRIC STABILITY")
        print("-" * 70)
        
        df = self.to_pandas()
        if len(df) > 0:
            # Display top N rows
            display_cols = [c for c in df.columns if not c.startswith("_")]
            print(df[display_cols].head(top_n).to_string(index=False, 
                                                         float_format=f'%.{precision}f'))
        else:
            print("(No results)")
        
        print("\n" + "=" * 70)
    
    def describe(self) -> pd.DataFrame:
        """Get statistical summary of all metrics.
        
        Returns:
            DataFrame with mean, std, min, max, etc. for each metric
        """
        pass
    
    def stable_top_k(self, k: int = 10, threshold: float = 0.8, 
                    metric: Optional[str] = None) -> List[Any]:
        """Find items that consistently appear in top-k across counterfactuals.
        
        Args:
            k: Size of top-k set
            threshold: Minimum fraction of runs where item must appear in top-k (0-1)
            metric: Metric to rank by (if None, uses first computed metric)
            
        Returns:
            List of item IDs that are stably in top-k
        """
        pass
    
    def _compute_stable_topk(self, k: int, threshold: float, metric: str) -> List[Any]:
        """Compute stable top-k on the fly."""
        pass
    
    def fragile(self, n: int = 5, metric: Optional[str] = None) -> List[Any]:
        """Find the n most fragile items (highest variability across runs).
        
        Args:
            n: Number of fragile items to return
            metric: Metric to analyze (if None, uses first computed metric)
            
        Returns:
            List of item IDs with highest coefficient of variation
        """
        pass
    
    def layer_sensitivity(self) -> Optional[pd.DataFrame]:
        """Analyze sensitivity by layer (if layer information is available).
        
        Returns:
            DataFrame with per-layer sensitivity statistics, or None if not available
        """
        pass
    
    def to_pandas(self) -> pd.DataFrame:
        """Export full summary as pandas DataFrame.
        
        Returns:
            DataFrame with all summary statistics
        """
        return self.result.summary.copy()
    
    def get_baseline(self) -> Any:
        """Get the baseline QueryResult.
        
        Returns:
            QueryResult from the unmodified network
        """
        pass
    
    def get_counterfactuals(self) -> List[Any]:
        """Get all counterfactual QueryResults.
        
        Returns:
            List of QueryResult objects from modified networks
        """
        pass
    
    def compare_items(self, item_id: Any, metric: Optional[str] = None) -> Dict[str, Any]:
        """Compare a specific item across baseline and counterfactuals.
        
        Args:
            item_id: ID of the item to compare
            metric: Metric to compare (if None, compares all metrics)
            
        Returns:
            Dictionary with baseline value, counterfactual distribution, and statistics
        """
        pass
