from typing import Dict, List, Optional, Any
from pydantic import BaseModel

class PrescriptionTarget(BaseModel):
    structure: str
    dose_gy: float
    fractions: int

class Prescription(BaseModel):
    targets: List[PrescriptionTarget]

class ConstraintSpec(BaseModel):
    structure: str
    type: str     # e.g., "DMax", "DMin", "V20"
    op: str       # ">=", "<="
    value_gy: float

class EvaluatedScenario(BaseModel):
    scenario_id: str
    dose_ref_uri: str

class GammaCriteria(BaseModel):
    dose_pct: float = 3.0
    distance_mm: float = 3.0

class EvaluationRunRequest(BaseModel):
    plan_id: str
    dose_ref_uri: str
    structure_masks_ref: str
    structure_index: Dict[str, int]
    prescription: Prescription
    constraints: List[ConstraintSpec] = []
    scenarios: List[EvaluatedScenario] = []
    reference_dose_uri: Optional[str] = None
    gamma_criteria: GammaCriteria = GammaCriteria()
    report_format: Optional[str] = None   # "JSON" | "PDF" | "HTML" | None

class DVHCurve(BaseModel):
    structure: str
    dose_gy: List[float]
    volume_pct: List[float]
    d_min: float
    d_max: float
    d_mean: float
    d95: Optional[float] = None
    d5: Optional[float] = None
    v20: Optional[float] = None

class ConstraintTableEntry(BaseModel):
    structure: str
    type: str
    op: str
    target: float
    achieved: float
    passthrough: bool

class PlanIndices(BaseModel):
    homogeneity_index: Optional[float] = None
    conformity_index: Optional[float] = None

class GammaAnalysisResult(BaseModel):
    pass_rate_pct: float
    mean_gamma: float
    max_gamma: float

class RobustSummary(BaseModel):
    per_scenario_dvh: List[Any] = []
    worst_case_constraints: List[Any] = []
    endpoint_bands: Dict[str, Dict[str, Dict[str, float]]] = {}

class EvaluationResult(BaseModel):
    evaluation_id: str
    dvh_curves: List[DVHCurve]
    constraint_table: List[ConstraintTableEntry] = []
    indices: PlanIndices = PlanIndices()
    gamma_analysis: Optional[GammaAnalysisResult] = None
    robust_summary: Optional[RobustSummary] = None
    report_uri: Optional[str] = None
    dvh_ref_uri: str
    metrics_ref_uri: str
