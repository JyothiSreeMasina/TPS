from typing import Dict, List, Optional, Tuple, Any
from pydantic import BaseModel, Field

class GridSpec(BaseModel):
    spacing_mm: Tuple[float, float, float]
    origin_mm: Optional[Tuple[float, float, float]] = None
    size: Optional[Tuple[int, int, int]] = None
    affine: Optional[List[List[float]]] = None

class PatientRef(BaseModel):
    dicom_study_uid: str
    ct_series_uid: Optional[str] = None
    rtstruct_uid: Optional[str] = None

class GeometryBuildRequest(BaseModel):
    patient_ref: PatientRef
    grid_spec: Optional[GridSpec] = None
    hu_to_density_model: str = "SCHNEIDER"
    structure_name_map: Optional[Dict[str, List[str]]] = None
    data_root_override: Optional[str] = None

class CTMetadata(BaseModel):
    patient_name: str
    modality: str
    num_slices: int

class GeometryResult(BaseModel):
    geometry_id: str
    density_grid_uri: str
    structure_masks_uri: str
    structure_index: Dict[str, int]
    grid_spec: GridSpec
    frame_of_reference_uid: str
    ct_metadata: CTMetadata
    cache_key: str
