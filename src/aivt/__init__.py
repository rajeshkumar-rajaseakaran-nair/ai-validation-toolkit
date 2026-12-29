"""AI Validation Toolkit (aivt).

Open-source checks for validating AI systems whose outputs are
non-deterministic: metamorphic testing, statistical oracles, grounding
(hallucination) checks and business-outcome validation for AI agents.
"""

from .core import CheckResult, ValidationReport
from .metamorphic import (MetamorphicRelation, TEXT_RELATIONS, run_metamorphic,
                          paraphrase, same_numbers, equal_normalized)
from .oracle import (non_inferiority, required_sample_size, run_repeated,
                     consistency, wilson_interval, wilson_lower_bound)
from .grounding import check_grounding, split_claims, overlap_verifier
from .outcome import (validate_outcome, no_duplicate, field_equals, conserved,
                      within_bounds, invariant)
from .suite import combine

__version__ = "0.1.0"

__all__ = [
    "CheckResult", "ValidationReport",
    "MetamorphicRelation", "TEXT_RELATIONS", "run_metamorphic", "paraphrase",
    "same_numbers", "equal_normalized",
    "non_inferiority", "required_sample_size", "run_repeated", "consistency",
    "wilson_interval", "wilson_lower_bound",
    "check_grounding", "split_claims", "overlap_verifier",
    "validate_outcome", "no_duplicate", "field_equals", "conserved",
    "within_bounds", "invariant", "combine",
]
