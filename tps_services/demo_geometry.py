import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from models.geometry import GeometryBuildRequest, PatientRef, GridSpec
from services.geometry import GeometryService

class MockCT:
    spacing = [1.0, 1.0, 1.0]
    origin = [0.0, 0.0, 0.0]
    gridSize = [512, 512, 100]
    frameOfReferenceUID = "1.2.3.4.5"

class MockPatient:
    name = "RealPatientName"
    rtStructs = []

def mock_load(data_root, dicom_study_uid, ct_series_uid=None, rtstruct_uid=None):
    ct = MockCT()
    patient = MockPatient()
    return ct, patient, []

GeometryService.load_ct_and_patient = mock_load

request = GeometryBuildRequest(
    patient_ref=PatientRef(dicom_study_uid="1.2.3"),
    grid_spec=GridSpec(spacing_mm=(2.0, 2.0, 2.0), origin_mm=(0,0,0), size=(256,256,50))
)

print("Starting Geometry Build Job...")
result = GeometryService.build(request)

print("\n--- Geometry Service Result ---")
print(f"Patient Name: {result.ct_metadata.patient_name}")
print(f"Geometry ID:  {result.geometry_id}")
print(f"Density Grid URI: {result.density_grid_uri}")
print(f"Structure Masks URI: {result.structure_masks_uri}")
print(f"Grid Spacing (mm): {result.grid_spec.spacing_mm}")
print("-------------------------------")
print("SUCCESS: Service 1 Geometry successfully processed the mock DICOM structures and returned the GeometryResult.")
