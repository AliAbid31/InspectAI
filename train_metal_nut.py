import os
import glob
import random
import cv2 as cv
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

class DoubleConv(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Dropout2d(0.2),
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

class BCEDiceLoss(nn.Module):
    def __init__(self):
        super().__init__()
        self.bce = nn.BCELoss()

    def forward(self, pred, target):
        bce_loss = self.bce(pred, target)
        smooth = 1.0
        p_flat = pred.view(-1)
        t_flat = target.view(-1)
        intersection = (p_flat * t_flat).sum()
        dice_loss = 1.0 - ((2.0 * intersection + smooth) / (p_flat.sum() + t_flat.sum() + smooth))
        return bce_loss + (dice_loss * 2.0) 

class AugmentedNutDataset(Dataset):
    def __init__(self, base_dir="dataset/metal_nut", img_size=256, multiplier=10):
        self.img_size = img_size
        self.multiplier = multiplier 
        self.images = glob.glob(os.path.join(base_dir, "test", "*", "*.png"))
        if not self.images:
            raise FileNotFoundError(f"Aucune image trouvée dans '{base_dir}' !")

    def __len__(self):
        return len(self.images) * self.multiplier

    def __getitem__(self, idx):
        real_idx = idx % len(self.images)
        img_path = self.images[real_idx]

        img = cv.imread(img_path)
        img = cv.resize(img, (self.img_size, self.img_size))

        mask_path = img_path.replace(f"{os.sep}test{os.sep}", f"{os.sep}ground_truth{os.sep}").replace(".png", "_mask.png")
        if os.path.exists(mask_path):
            mask = cv.imread(mask_path, cv.IMREAD_GRAYSCALE)
            mask = cv.resize(mask, (self.img_size, self.img_size))
            mask = (mask > 0).astype(np.float32)
        else:
            mask = np.zeros((self.img_size, self.img_size), dtype=np.float32)

        angle = random.randint(0, 360)
        M = cv.getRotationMatrix2D((self.img_size / 2, self.img_size / 2), angle, 1.0)
        img = cv.warpAffine(img, M, (self.img_size, self.img_size))
        mask = cv.warpAffine(mask, M, (self.img_size, self.img_size), flags=cv.INTER_NEAREST)

        if random.random() > 0.5:
            img = cv.flip(img, 1)
            mask = cv.flip(mask, 1)
        if random.random() > 0.5:
            img = cv.flip(img, 0)
            mask = cv.flip(mask, 0)

        if random.random() > 0.5:
            brightness = random.uniform(0.7, 1.3)
            img = np.clip(img * brightness, 0, 255).astype(np.uint8)

        img_rgb = cv.cvtColor(img, cv.COLOR_BGR2RGB)
        img_t = torch.tensor(img_rgb.transpose((2, 0, 1)), dtype=torch.float32) / 255.0
        mask_t = torch.tensor(mask, dtype=torch.float32).unsqueeze(0)

        return img_t, mask_t

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"🚀 Training on {device} with Data Augmentation (x10)...")

    dataset = AugmentedNutDataset(base_dir="dataset/metal_nut", multiplier=10)
    loader = DataLoader(dataset, batch_size=8, shuffle=True)
    print(f"🔥 Dataset augmented : {len(dataset)} images generated.")

    model = DefectUNet().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-3, weight_decay=1e-5)
    criterion = BCEDiceLoss()

    model.train()
    epochs = 15

    for epoch in range(epochs):
        total_loss = 0.0
        for imgs, masks in loader:
            imgs, masks = imgs.to(device), masks.to(device)
            optimizer.zero_grad()
            preds = model(imgs)
            loss = criterion(preds, masks)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        print(f"Epoch [{epoch+1}/{epochs}] - Loss : {total_loss / len(loader):.4f}")

    save_path = os.path.join("backend", "models", "unet_defect.pth")
    torch.save(model.state_dict(), save_path)
    print(f"\n✅ Model saved : {save_path}")

if __name__ == "__main__":
    main()