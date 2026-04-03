import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from models.evaluation import EvaluationRunRequest, Prescription, PrescriptionTarget, ConstraintSpec
from services.evaluation import EvaluationService

request = EvaluationRunRequest(
    plan_id="plan-777",
    dose_ref_uri="/data/artifacts/nominal-dose.npy",
    structure_masks_ref="/data/artifacts/structure-masks.npy",
    structure_index={"PTV": 1, "Spinal_Cord": 2},
    prescription=Prescription(
        targets=[
            PrescriptionTarget(structure="PTV", dose_gy=60.0, fractions=30)
        ]
    ),
    constraints=[
        ConstraintSpec(structure="PTV", type="DMIN", op=">=", value_gy=57.0),
        ConstraintSpec(structure="Spinal_Cord", type="DMAX", op="<=", value_gy=45.0)
    ]
)

print("--- Starting Evaluation Run ---")
result = EvaluationService.run(request)

print(f"\nEvaluation ID: {result.evaluation_id}\n")

print("--- DVH Statistics (Dose / Constraints) ---")
for curve in result.dvh_curves:
    print(f"Structure: {curve.structure}")
    print(f"  D_min:  {curve.d_min:>6.2f} Gy")
    print(f"  D_max:  {curve.d_max:>6.2f} Gy")
    print(f"  D_mean: {curve.d_mean:>6.2f} Gy")
    print(f"  D95:    {curve.d95:>6.2f} Gy  |  D5: {curve.d5:>6.2f} Gy")
    print(f"  V20:    {curve.v20:>6.2f} %")
    print("")

print("--- Constraint Check Results ---")
for entry in result.constraint_table:
    status = "PASS" if entry.passthrough else "FAIL"
    print(f"[{status}] {entry.structure} {entry.type} {entry.op} {entry.target} Gy (Achieved: {entry.achieved:.2f})")

print(f"\nCalculated Homogeneity Index (hi): {result.indices.homogeneity_index if result.indices.homogeneity_index else 'N/A'}")
print("---------------------------------")
print("SUCCESS: Evaluation workflow completed via Geometry arrays mock.")
