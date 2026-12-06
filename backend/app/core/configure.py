from pydantic_settings import BaseSettings
import torch

class settings(BaseSettings):
    PROJECT_NAME: str = "InspectAI Quality Control API"
    API_V1_STR: str = "/api/v1"
    
    MODEL_PATH: str = "models/unet_defect.pth"
    
    DEVICE: str = "cuda" if torch.cuda.is_available() else "cpu"
    
    DEFECT_THRESHOLD: float = 0.5    
    MIN_DEFECT_PIXELS: int = 50      
    PIXEL_TO_MM_RATIO: float = 0.1   

settings = settings()