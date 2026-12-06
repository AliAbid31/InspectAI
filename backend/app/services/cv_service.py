import cv2 as cv
import numpy as np
from app.core.configure import settings
from app.schemas.inspection import Dimensions

class CVService:
    @staticmethod
    def decode_image(file_bytes: bytes) -> np.ndarray:
        """Converts the raw bytes of the network file into a NumPy array in BGR format."""
        nparr = np.frombuffer(file_bytes, np.uint8)
        img = cv.imdecode(nparr, cv.IMREAD_COLOR)
        if img is None:
            raise ValueError("The file is not a valid image.")
        return img

    @staticmethod
    def normalize_illumination(img_bgr: np.ndarray) -> np.ndarray:
        """Isolate the illumination and apply CLAHE in the LAB space without affecting the colors."""
        lab = cv.cvtColor(img_bgr, cv.COLOR_BGR2LAB)
        l, a, b = cv.split(lab)
        clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_eq = clahe.apply(l)
        return cv.cvtColor(cv.merge((l_eq, a, b)), cv.COLOR_LAB2BGR)

    @classmethod
    def extract_dimensions(cls, img_bgr: np.ndarray) -> tuple[np.ndarray, Dimensions]:
        """DDetects the external contours of the piece and calculates its dimensions in mm."""
        normalized = cls.balance_metallic_lighting(img_bgr)
        gray = cv.cvtColor(normalized, cv.COLOR_BGR2GRAY)
        blurred = cv.GaussianBlur(gray, (5, 5), cv.BORDER_DEFAULT)
        
        edges = cv.Canny(blurred, 40, 120)
        dilated = cv.dilate(edges, np.ones((3, 3), np.uint8), iterations=2)
        
        contours, _ = cv.findContours(dilated, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return normalized, Dimensions(width_mm=0.0, height_mm=0.0)

        main_contour = max(contours, key=cv.contourArea)
        
        rect = cv.minAreaRect(main_contour)
        (center_x, center_y), (width_px, height_px), angle = rect
        
        dimensions = Dimensions(
            width_mm=round(width_px * settings.PIXEL_TO_MM_RATIO, 2),
            height_mm=round(height_px * settings.PIXEL_TO_MM_RATIO, 2)
        )
        
        return normalized, dimensions