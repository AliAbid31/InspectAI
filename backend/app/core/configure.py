import os
import torch
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "InspectAI - Metal Nut QC"
    API_V1_STR: str = "/api/v1"
    
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    MODEL_PATH: str = os.path.join(BASE_DIR, "models", "unet_defect.pth")
    
    DEVICE: str = "cuda" if torch.cuda.is_available() else "cpu"
    
    DEFECT_PROB_THRESHOLD: float = 0.5   
    MIN_DEFECT_PIXELS: int = 40         
    PIXEL_TO_MM_RATIO: float = 0.08      

settings = Settings()