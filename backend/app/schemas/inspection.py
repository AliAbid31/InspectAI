from pydantic import BaseModel, Field
from typing import Optional

class Dimensions(BaseModel):
    width_mm: float = Field(..., description="Width in millimeters")
    height_mm: float = Field(..., description="Height in millimeters")

class InspectionResponse(BaseModel):
    verdict: str = Field(..., example="FAIL", description="'PASS' or 'FAIL'")
    confidence: float = Field(..., example=0.94, description="Confidence level between 0.0 and 1.0")
    defect_detected: bool = Field(..., description="True if a defect is present, False otherwise")
    dimensions: Dimensions
    mask_base64: Optional[str] = Field(None, description="Binary PNG mask encoded in base64 for Canvas display")