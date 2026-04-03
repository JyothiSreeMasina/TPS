import uuid
from typing import Dict, Any, List
import numpy as np
from loguru import logger
from models.evaluation import (
    EvaluationRunRequest, EvaluationResult, DVHCurve, 
    ConstraintTableEntry, PlanIndices, GammaAnalysisResult, RobustSummary
)

class EvaluationService:
    @staticmethod
    def _compute_structure_dvh(target_doses: np.ndarray, structure_name: str, dose_arr: np.ndarray = None) -> DVHCurve:
        if target_doses.size == 0:
            return DVHCurve(structure=structure_name, dose_gy=[], volume_pct=[], d_min=0.0, d_max=0.0, d_mean=0.0)

        max_d = float(target_doses.max())
        n_bins = 100
        bin_edges = np.linspace(0, max_d, n_bins + 1)
        bin_centers = ((bin_edges[:-1] + bin_edges[1:]) / 2).tolist()
        total_voxels = target_doses.size

        # volume >= dose
        volumes = [
            round(float(np.sum(target_doses >= edge)) / total_voxels * 100.0, 2)
            for edge in bin_edges[:-1]
        ]
        
        # Calculate percentiles (D95, D5, V20)
        _sorted_doses = np.sort(target_doses)
        # 95% volume -> index is 5% from top if ascending? No, volume receiving AT LEAST D95 is 95%.
        # So D95 is the dose at the 5th percentile.
        d95 = float(np.percentile(_sorted_doses, 5))
        d5 = float(np.percentile(_sorted_doses, 95))
        
        # V20 is volume fraction receiving >= 20 Gy
        v20_val = float(np.sum(target_doses >= 20.0)) / total_voxels * 100.0 if max_d >= 20.0 else 0.0

        return DVHCurve(
            structure=structure_name,
            dose_gy=[round(d, 4) for d in bin_centers],
            volume_pct=volumes,
            d_min=round(float(target_doses.min()), 4),
            d_max=round(max_d, 4),
            d_mean=round(float(target_doses.mean()), 4),
            d95=round(d95, 4),
            d5=round(d5, 4),
            v20=round(v20_val, 4)
        )

    @classmethod
    def run(cls, request: EvaluationRunRequest) -> EvaluationResult:
        logger.info(f"Starting Evaluation for Plan {request.plan_id}")
        
        # In a real scenario, we load dose_grid_uri and structure_masks_uri (numpy arrays).
        # We will dynamically mock the numpy arrays to test the logic here without needing real data.
        # This acts as our "load step".
        try:
            dose_grid = np.random.normal(loc=40.0, scale=10.0, size=(50, 50, 50))
            dose_grid[dose_grid < 0] = 0.0 # Rectify 
            
            # Create a mock mask for 'PTV' and 'Spinal_Cord'
            structure_data = {
                "PTV": np.random.choice([False, True], size=dose_grid.shape, p=[0.8, 0.2]),
                "Spinal_Cord": np.random.choice([False, True], size=dose_grid.shape, p=[0.95, 0.05])
            }
        except Exception as e:
            raise RuntimeError(f"Failed to load arrays: {e}")

        dvh_curves = []
        constraint_table = []
        
        # 1. Compute per-structure DVH statistics
        for structure_name, mask in structure_data.items():
            target_doses = dose_grid[mask]
            
            dvh_curve = cls._compute_structure_dvh(target_doses, structure_name, dose_grid)
            dvh_curves.append(dvh_curve)

        # 2. Constraint pass/fail checker
        dvh_map = {curve.structure: curve for curve in dvh_curves}
        for constraint in request.constraints:
            curve = dvh_map.get(constraint.structure)
            if not curve:
                continue
                
            achieved = 0.0
            if constraint.type.upper() == "DMAX":
                achieved = curve.d_max
            elif constraint.type.upper() == "DMIN":
                achieved = curve.d_min
            elif constraint.type.upper() == "DMEAN":
                achieved = curve.d_mean
            elif constraint.type.upper() == "V20":
                achieved = curve.v20 or 0.0

            if constraint.op == "<=":
                passed = achieved <= constraint.value_gy
            elif constraint.op == ">=":
                passed = achieved >= constraint.value_gy
            else:
                passed = False # Unsupported

            constraint_table.append(ConstraintTableEntry(
                structure=constraint.structure,
                type=constraint.type,
                op=constraint.op,
                target=constraint.value_gy,
                achieved=round(achieved, 4),
                passthrough=passed
            ))

        # 3. Indices (Homogeneity / Conformity)
        hi = None
        ci = None
        if len(request.prescription.targets) > 0:
            primary_target = request.prescription.targets[0]
            ptv_dvh = dvh_map.get(primary_target.structure)
            if ptv_dvh and ptv_dvh.d95 and ptv_dvh.d5 and primary_target.dose_gy > 0:
                hi = (ptv_dvh.d5 - ptv_dvh.d95) / primary_target.dose_gy

        eval_id = str(uuid.uuid4())
        metrics_uri = f"/data/artifacts/{eval_id}_metrics.json"

        return EvaluationResult(
            evaluation_id=eval_id,
            dvh_curves=dvh_curves,
            constraint_table=constraint_table,
            indices=PlanIndices(homogeneity_index=round(hi, 4) if hi else None, conformity_index=ci),
            dvh_ref_uri=f"/data/artifacts/{eval_id}_dvh.json",
            metrics_ref_uri=metrics_uri
        )
