import uuid
from typing import Dict, Any
from models.geometry import GeometryBuildRequest, GeometryResult, GridSpec, CTMetadata
from loguru import logger

class PlannerError(RuntimeError):
    pass

class GeometryService:
    @staticmethod
    def load_ct_and_patient(data_root: str, dicom_study_uid: str, ct_series_uid: str = None, rtstruct_uid: str = None):
        """Mock version of loading CT and patient data from OpenTPS data root."""
        from opentps.core.io import dataLoader
        from opentps.core.data.images import CTImage
        from opentps.core.data._rtStruct import RTStruct
        from opentps.core.data import Patient

        data_list = dataLoader.readData(data_root)
        if not data_list:
            raise PlannerError("No data found in OpenTPS data root")

        ct = None
        patient = None
        found_rt_structs = []

        for item in data_list:
            if isinstance(item, CTImage):
                ct = item
                patient = item.patient
            elif isinstance(item, RTStruct):
                found_rt_structs.append(item)

        if not ct:
            raise PlannerError("No CT found in patient data")

        if not patient:
            patient = Patient(name="Unknown")

        for rt in found_rt_structs:
            if rt not in patient.rtStructs:
                patient.appendPatientData(rt)

        return ct, patient, found_rt_structs

    @staticmethod
    def _create_mock_density_grid(ct) -> str:
        # Mock logic to 'save' density grid
        uri = f"/data/artifacts/{uuid.uuid4()}_density_grid.npy"
        logger.info(f"Saved density grid to {uri}")
        return uri

    @staticmethod
    def _create_mock_structure_masks(patient) -> tuple[str, Dict[str, int]]:
        uri = f"/data/artifacts/{uuid.uuid4()}_structure_masks.npy"
        index = {}
        for i, rt_struct in enumerate(patient.rtStructs):
            for j, contour in enumerate(rt_struct.contours):
                # arbitrary index logic
                index[contour.name] = i * 100 + j + 1
        return uri, index

    @classmethod
    def build(cls, request: GeometryBuildRequest) -> GeometryResult:
        data_root = request.data_root_override or "./data/clinical"
        
        # 1. Extract CT loading (using the simplified mock data root loading mechanism for now)
        try:
            ct, patient, found_rt_structs = cls.load_ct_and_patient(
                data_root=data_root,
                dicom_study_uid=request.patient_ref.dicom_study_uid,
                ct_series_uid=request.patient_ref.ct_series_uid,
                rtstruct_uid=request.patient_ref.rtstruct_uid
            )
        except PlannerError as e:
            logger.error(f"Error loading CT and patient: {e}")
            raise

        # 2. Convert raw clinical DICOM imaging to computation-ready voxel models / Resample
        density_grid_uri = cls._create_mock_density_grid(ct)
        structure_masks_uri, structure_index = cls._create_mock_structure_masks(patient)

        geometry_id = str(uuid.uuid4())
        
        if request.grid_spec:
            final_grid_spec = request.grid_spec
        else:
            final_grid_spec = GridSpec(
                spacing_mm=tuple(ct.spacing),
                origin_mm=tuple(ct.origin),
                size=tuple(ct.gridSize),
                affine=[[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
            )

        ct_md = CTMetadata(
            patient_name=patient.name,
            modality="CT",
            num_slices=ct.gridSize[2] if ct.gridSize else 0
        )

        return GeometryResult(
            geometry_id=geometry_id,
            density_grid_uri=density_grid_uri,
            structure_masks_uri=structure_masks_uri,
            structure_index=structure_index,
            grid_spec=final_grid_spec,
            frame_of_reference_uid=getattr(ct, "frameOfReferenceUID", "unknown"),
            ct_metadata=ct_md,
            cache_key=str(hash(f"{request.patient_ref.dicom_study_uid}_{request.grid_spec}"))
        )
