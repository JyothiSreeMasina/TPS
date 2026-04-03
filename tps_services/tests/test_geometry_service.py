import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from models.geometry import GeometryBuildRequest, PatientRef, GridSpec
from services.geometry import GeometryService, PlannerError

class MockCT:
    spacing = [1.0, 1.0, 1.0]
    origin = [0.0, 0.0, 0.0]
    gridSize = [512, 512, 100]
    frameOfReferenceUID = "1.2.3.4.5"

class MockPatient:
    name = "TestPatient"
    rtStructs = []

def test_geometry_service_mock_build(monkeypatch):
    # Mock load_ct_and_patient
    def mock_load(data_root, dicom_study_uid, ct_series_uid=None, rtstruct_uid=None):
        ct = MockCT()
        patient = MockPatient()
        return ct, patient, []
    
    monkeypatch.setattr(GeometryService, 'load_ct_and_patient', mock_load)

    request = GeometryBuildRequest(
        patient_ref=PatientRef(dicom_study_uid="1.2.3"),
        grid_spec=GridSpec(spacing_mm=(2.0, 2.0, 2.0), origin_mm=(0,0,0), size=(256,256,50))
    )

    result = GeometryService.build(request)
    
    assert result.ct_metadata.patient_name == "TestPatient"
    assert result.geometry_id is not None
    assert result.grid_spec.spacing_mm == (2.0, 2.0, 2.0)
    assert result.density_grid_uri.endswith(".npy")
