"""Experiment dataclass and deterministic ID computation.

An ``Experiment`` captures everything required to reproduce a DSL v2 query
execution: the query, its provenance metadata, environment, and the paths to
serialised result artifacts.

Design notes
------------
* The dataclass is intentionally *not* frozen – we need to be able to stamp
  the ``id`` field after construction.
* ``compute_id()`` is deterministic: identical inputs always produce the same
  24-character hex ID (SHA-256 over canonical JSON of the key fields).
* Volatile fields (timestamps, timings, absolute paths) are **excluded** from
  the hash so that re-running the same experiment on the same data always
  produces the same ID.
"""

from __future__ import annotations

import dataclasses
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .utils import canonical_json, stable_hash


@dataclasses.dataclass
class Experiment:
    """Immutable record of a single experiment execution.

    Fields
    ------
    id : str
        24-hex-char prefix of the full SHA-256 hash (``id_full``).
    id_full : str
        Full 64-char SHA-256 hash used as the canonical experiment identifier.
    created_utc : str
        ISO-8601 UTC timestamp of when the experiment was created.
    py3plex_version : str
        py3plex version string at the time of execution.
    engine : str
        Execution engine used (e.g. ``"dsl_v2_executor"``).
    query : dict
        Sub-fields: ``original`` (str|None), ``ast_hash`` (str),
        ``ast_summary`` (str), ``normalized`` (dict), ``params`` (dict).
    randomness : dict
        Sub-fields: ``seed`` (int|None), ``n_samples`` (int|None),
        ``method`` (str|None), ``uq`` (dict|None).
    backend : dict
        Sub-fields: ``graph_backend`` (str), ``algo_backends`` (list[str]),
        ``fast_path`` (bool).
    network_fingerprint : dict
        Sub-fields: ``node_count``, ``edge_count``, ``layer_count``,
        ``layers`` (list[str]), ``fingerprint_hash`` (str).
    environment : dict
        Sub-fields from :func:`py3plex.experiments.env.get_environment_fingerprint`.
    performance : dict
        Sub-fields: ``stage_ms`` (dict[str,float]), ``total_ms`` (float).
    artifacts : dict
        Sub-fields: ``result_table`` (dict), ``result_object`` (dict|None),
        ``logs`` (dict|None).
    notes : str | None
        Free-text annotation.
    tags : list[str]
        Arbitrary tags for filtering / search.
    """

    # --- identity ---
    id: str = ""
    id_full: str = ""
    created_utc: str = ""

    # --- provenance ---
    py3plex_version: str = ""
    engine: str = ""

    # --- query ---
    query: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- randomness ---
    randomness: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- backend ---
    backend: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- network ---
    network_fingerprint: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- environment ---
    environment: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- performance ---
    performance: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- artifacts ---
    artifacts: Dict[str, Any] = dataclasses.field(default_factory=dict)

    # --- metadata ---
    notes: Optional[str] = None
    tags: List[str] = dataclasses.field(default_factory=list)

    # ------------------------------------------------------------------
    # ID computation
    # ------------------------------------------------------------------

    def compute_id(self) -> str:
        """Compute the deterministic experiment ID from stable fields.

        Hashed fields (volatile fields such as timestamps / timings are **excluded**):

        * ``py3plex_version``
        * ``engine``
        * ``query.ast_hash``, ``query.normalized``, ``query.params``
        * ``randomness`` (seed, n_samples, method, uq)
        * ``backend`` (graph_backend, algo_backends, fast_path)
        * ``network_fingerprint`` (node_count, edge_count, layer_count, layers, fingerprint_hash)
        * ``environment.env_hash``

        Returns:
            24-character hex string (prefix of full SHA-256).
        """
        pass

    # ------------------------------------------------------------------
    # Serialisation helpers
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable dictionary representation."""
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Experiment":
        """Reconstruct an Experiment from a dictionary (e.g. loaded from JSON).

        Unknown keys are silently ignored so that forward-compatible loading
        works when new fields are added in later versions.

        Args:
            data: Dictionary previously produced by :meth:`to_dict`.

        Returns:
            Experiment instance.
        """
        known = {f.name for f in dataclasses.fields(cls)}
        filtered = {k: v for k, v in data.items() if k in known}
        return cls(**filtered)

    # ------------------------------------------------------------------
    # Normalisation helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _normalize_query(provenance: Dict[str, Any]) -> Dict[str, Any]:
        """Build the ``query.normalized`` dict from a provenance record.

        Strips volatile fields (timestamps, absolute paths, timing) and returns
        a stable, canonical representation suitable for hashing.

        Args:
            provenance: ``result.meta["provenance"]`` dict.

        Returns:
            Normalized query dict.
        """
        pass

    @classmethod
    def from_provenance(
        cls,
        provenance: Dict[str, Any],
        *,
        artifacts: Optional[Dict[str, Any]] = None,
        notes: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> "Experiment":
        """Build an Experiment from a DSL v2 provenance dict.

        This is the primary integration point with QueryResult:
        ``result.meta["provenance"]`` is passed here.

        Args:
            provenance: Provenance dict from ``QueryResult.meta["provenance"]``.
            artifacts: Optional artifact metadata dict.
            notes: Optional free-text notes.
            tags: Optional list of tags.

        Returns:
            Experiment with ``id`` already computed.
        """
        pass
