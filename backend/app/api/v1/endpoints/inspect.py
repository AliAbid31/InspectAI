from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.schemas.inspection import InspectionResponse
from app.services.cv_service import CVService
from app.services.dl_service import DeepLearningService

router = APIRouter()
cv_service = CVService()
dl_service = DeepLearningService()

@router.post("inspect/", response_model=InspectionResponse, status_code=status.HTTP_200_OK, summary="Inspect an uploaded image for defects", description="This endpoint accepts an image file, processes it to detect defects, and returns the inspection results including dimensions and a defect mask.")
async def inspect_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file type. Please upload an image.")
    contents = await file.read()
    try:
        img_bgr = cv_service.decode_image(contents)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


    processed_image, dimensions = cv_service.extract_dimensions(img_bgr)
    
    has_defect, confidence, mask_b64 = dl_service.run_inference(processed_image)

    return InspectionResponse(
        verdict="FAIL" if has_defect else "PASS",
        confidence=confidence,
        defect_detected=has_defect,
        dimensions=dimensions,
        mask_base64=mask_b64
    )