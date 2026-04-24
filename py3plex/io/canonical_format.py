"""
Canonical table format for zero-loss multilayer network interchange.

This module implements the canonical schema for lossless roundtrip:
- NODES table: node (ID), layer (string), plus optional attributes
- EDGES table: source, target, source_layer, target_layer, plus optional attributes
"""

import json
import numpy as np
import pandas as pd
from typing import Tuple, Any, Dict
import py3plex

from py3plex.core.multinet import multi_layer_network
from py3plex.exceptions import Py3plexIOError


class ConversionError(Py3plexIOError):
    """Error during network conversion."""
    pass


def _encode_attribute(value: Any) -> Any:
    """
    Encode a single attribute value for serialization.
    
    Handles:
    - numpy arrays → list
    - numpy scalars → Python scalars
    - complex types (dict/list/set/tuple) → JSON string
    - scalars → unchanged
    """
    # Handle numpy types
    if isinstance(value, np.ndarray):
        return value.tolist()
    elif isinstance(value, (np.integer, np.floating)):
        return value.item()
    elif isinstance(value, np.bool_):
        return bool(value)
    
    # Handle complex types with JSON encoding
    elif isinstance(value, (dict, list, set, tuple)):
        if isinstance(value, set):
            value = list(value)
        return json.dumps(value, sort_keys=True, ensure_ascii=False)
    
    # Scalars pass through
    return value


def _decode_attribute(value: Any) -> Any:
    """
    Decode an attribute value from serialization.
    
    Attempts to parse JSON strings back to original types.
    """
    if isinstance(value, str):
        # Try to parse as JSON
        if value.startswith(('[', '{', '"')):
            try:
                return json.loads(value)
            except (json.JSONDecodeError, ValueError):
                pass
    return value


def _encode_attributes(attrs: Dict[str, Any]) -> Dict[str, Any]:
    """Encode all attributes in a dictionary."""
    return {k: _encode_attribute(v) for k, v in attrs.items()}


def _decode_attributes(attrs: Dict[str, Any]) -> Dict[str, Any]:
    """Decode all attributes in a dictionary."""
    pass


def network_to_tables(net: multi_layer_network) -> Tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Convert multi_layer_network to canonical table format.
    
    Returns NODES and EDGES tables with all multilayer identity preserved.
    
    Canonical Schema:
    - NODES: node (ID), layer (string), plus optional attributes
    - EDGES: source, target, source_layer, target_layer, plus optional attributes
    
    Args:
        net: multi_layer_network instance
        
    Returns:
        Tuple of (nodes_df, edges_df, metadata_dict)
        
    Raises:
        ConversionError: If conversion fails
    """
    pass


def tables_to_network(
    nodes_df: pd.DataFrame,
    edges_df: pd.DataFrame,
    metadata: dict
) -> multi_layer_network:
    """
    Convert canonical tables back to multi_layer_network.
    
    Args:
        nodes_df: DataFrame with columns: node, layer, plus attributes
        edges_df: DataFrame with columns: source, target, source_layer, target_layer, plus attributes
        metadata: Network metadata dict
        
    Returns:
        multi_layer_network instance
        
    Raises:
        ConversionError: If conversion fails
    """
    pass
