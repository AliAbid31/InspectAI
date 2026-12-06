import torch
import torch.nn as nn
import numpy as np
import cv2 as cv
import base64
from app.core.configure import settings

class DoubleConv(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )
    def forward(self, x): return self.net(x)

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
        self._load_weights()
        self.model.eval() 

    def _load_weights(self):
        try:
            state_dict = torch.load(settings.MODEL_PATH, map_location=self.device)
            self.model.load_state_dict(state_dict)
            print(f"✅ Pytorch Model loaded successfully on {self.device}")
        except FileNotFoundError:
            print("⚠️ Model's weights not found. Running in random weights mode (Dev Mode).")

    def run_inference(self, img_bgr: np.ndarray) -> tuple[bool, float, str]:
        orig_h, orig_w = img_bgr.shape[:2]
        
        img_resized = cv.resize(img_bgr, (256, 256))
        img_rgb = cv.cvtColor(img_resized, cv.COLOR_BGR2RGB)
        tensor = torch.tensor(img_rgb, dtype=torch.float32).permute(2, 0, 1) / 255.0
        tensor = tensor.unsqueeze(0).to(self.device)  # Ajout de la dimension Batch [1, 3, 256, 256]

        with torch.no_grad():
            output_mask = self.model(tensor)

        pred_mask = output_mask.squeeze().cpu().numpy()  # Matrice 256x256
        
        defect_pixel_count = np.sum(pred_mask > settings.DEFECT_THRESHOLD)
        has_defect = bool(defect_pixel_count > settings.MIN_DEFECT_PIXELS)
        confidence = float(np.max(pred_mask)) if has_defect else float(1.0 - np.mean(pred_mask))

        binary_mask = (pred_mask > settings.DEFECT_THRESHOLD).astype(np.uint8) * 255
        binary_mask_upscaled = cv.resize(binary_mask, (orig_w, orig_h), interpolation=cv.INTER_NEAREST)
        
        _, buffer = cv.imencode('.png', binary_mask_upscaled)
        mask_base64 = base64.b64encode(buffer).decode('utf-8')

        return has_defect, round(confidence, 2), mask_base64