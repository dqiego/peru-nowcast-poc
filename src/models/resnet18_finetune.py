"""ResNet18 fine-tuned para regresión de pobreza distrital sobre tiles Sentinel-2.

Adapta la primera convolución a 6 canales (RGB+NIR+SWIR1+SWIR2) y reemplaza
el classifier head por una regresión escalar.

Uso desde Python:
    from src.models.resnet18_finetune import build_model, train_step
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torchvision.models as tv_models


def build_model(num_input_channels: int = 6, pretrained: bool = True) -> nn.Module:
    """ResNet18 con primera conv adaptada y head escalar."""
    weights = tv_models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None
    model = tv_models.resnet18(weights=weights)

    if num_input_channels != 3:
        old_conv = model.conv1
        model.conv1 = nn.Conv2d(
            num_input_channels,
            old_conv.out_channels,
            kernel_size=old_conv.kernel_size,
            stride=old_conv.stride,
            padding=old_conv.padding,
            bias=False,
        )
        with torch.no_grad():
            # Repite los 3 canales pre-entrenados para los canales adicionales
            new_w = model.conv1.weight
            for i in range(num_input_channels):
                new_w[:, i, :, :] = old_conv.weight[:, i % 3, :, :].clone()

    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, 1)
    return model


def train_step(
    model: nn.Module,
    batch_x: torch.Tensor,
    batch_y: torch.Tensor,
    optimizer: torch.optim.Optimizer,
    criterion: nn.Module,
) -> float:
    model.train()
    optimizer.zero_grad()
    pred = model(batch_x).squeeze(-1)
    loss = criterion(pred, batch_y)
    loss.backward()
    optimizer.step()
    return loss.item()


def predict(model: nn.Module, batch_x: torch.Tensor) -> torch.Tensor:
    model.eval()
    with torch.no_grad():
        return model(batch_x).squeeze(-1)
