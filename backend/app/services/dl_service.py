import torch
import torch.nn as nn
import numpy as np
import cv2 as cv
import base64
from app.core.configure import settings
import os

class DoubleConv(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Dropout(0.2),
            nn.Conv2d(out_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )
    def forward(self, x): return self.conv(x)

class DefectUNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.inc = DoubleConv(3, 32)
        self.down = nn.Sequential(nn.MaxPool2d(2), DoubleConv(32, 64))
        self.up = nn.ConvTranspose2d(64, 32, kernel_size=2, stride=2)
        self.outc = nn.Sequential(DoubleConv(64, 32), nn.Conv2d(32, 1, 1))

    def forward(self, x):
        x1 = self.inc(x)
        x2 = self.down(x1)
        x_up = self.up(x2)
        x = self.outc(torch.cat([x_up, x1], dim=1))
        return torch.sigmoid(x)  

class DeepLearningService:
    def __init__(self):
        self.device = torch.device(settings.DEVICE)
        self.model = DefectUNet().to(self.device)
        self._load_model()
        self.model.eval() 

    def _load_model(self) -> bool:
        if os.path.exists(settings.MODEL_PATH):
            try:
                state_dict = torch.load(settings.MODEL_PATH, map_location=self.device)
                self.model.load_state_dict(state_dict)
                print(f"✅ Model PyTorch loaded from {settings.MODEL_PATH} on {self.device}")
                return True
            except Exception as e:
                print(f"❌ Error while loading the weights : {e}")
        else:
            print(f"⚠️ File not found : {settings.MODEL_PATH}. Execution in mode random weights.")
        return False

    def predict(self, img_bgr: np.ndarray) -> tuple[bool, float, str]:
        orig_h, orig_w = img_bgr.shape[:2]
        
        img_resized = cv.resize(img_bgr, (256, 256))
        img_rgb = cv.cvtColor(img_resized, cv.COLOR_BGR2RGB)
        tensor = torch.tensor(img_rgb.transpose((2, 0, 1)), dtype=torch.float32) / 255.0
        tensor = tensor.unsqueeze(0).to(self.device) 

        with torch.no_grad():
            output = self.model(tensor)

        pred_mask = output.squeeze().cpu().numpy() 
        
        defect_pixels = np.sum(pred_mask > settings.DEFECT_PROB_THRESHOLD)
        has_defect = bool(defect_pixels > settings.MIN_DEFECT_PIXELS)
        
        confidence = float(np.max(pred_mask)) if has_defect else float(1.0 - np.mean(pred_mask))

        mask_binary = (pred_mask > settings.DEFECT_PROB_THRESHOLD).astype(np.uint8) * 255
        mask_upscaled = cv.resize(mask_binary, (orig_w, orig_h), interpolation=cv.INTER_NEAREST)
        
        _, buffer = cv.imencode('.png', mask_upscaled)
        mask_base64 = base64.b64encode(buffer).decode('utf-8')

        return has_defect, round(confidence, 2), mask_base64