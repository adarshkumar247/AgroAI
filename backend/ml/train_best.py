"""AgroAI Best-Training Pipeline: Label Smoothing + ReduceLROnPlateau + Early Stopping.

Builds on the current best checkpoint (94.24%) and trains longer with
stronger regularization to push validation accuracy higher, especially on
the tricky tomato disease classes.
"""

import os
import sys
import time
import json
import argparse
from typing import Dict, Any, Optional

import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.app.ai.model import AgroDiseaseClassifier
from backend.ml.dataset import DatasetConfig, prepare_dataloaders
from backend.ml.evaluate import evaluate_model


class LabelSmoothingCrossEntropy(nn.Module):
    """CrossEntropy with label smoothing for better generalization."""
    def __init__(self, smoothing: float = 0.1, num_classes: int = 11):
        super().__init__()
        self.smoothing = smoothing
        self.num_classes = num_classes

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        confidence = 1.0 - self.smoothing
        log_probs = torch.nn.functional.log_softmax(logits, dim=-1)
        nll = torch.nn.functional.nll_loss(log_probs, targets, reduction="none")
        smooth_loss = -log_probs.mean(dim=-1)
        return (confidence * nll + self.smoothing * smooth_loss).mean()


class EarlyStopping:
    """Stops training when validation loss stops improving."""
    def __init__(self, patience: int = 5, min_delta: float = 1e-4):
        self.patience = patience
        self.min_delta = min_delta
        self.counter = 0
        self.best_loss = float("inf")
        self.early_stop = False

    def step(self, val_loss: float) -> bool:
        if val_loss < self.best_loss - self.min_delta:
            self.best_loss = val_loss
            self.counter = 0
        else:
            self.counter += 1
            if self.counter >= self.patience:
                self.early_stop = True
        return self.early_stop


def train_best(
    data_dir: str,
    checkpoint_path: str = "backend/models/best_model.pth",
    save_path: str = "backend/models/best_model.pth",
    epochs: int = 15,
    batch_size: int = 16,
    lr: float = 2e-5,
    val_split: float = 0.20,
    device: str = "cpu",
    smoothing: float = 0.1,
    patience: int = 5,
) -> Dict[str, Any]:
    print("=" * 70)
    print(" AgroAI Best-Training: Label Smoothing + ReduceLROnPlateau + EarlyStop")
    print("=" * 70)
    print(f"Dataset directory : {data_dir}")
    print(f"Starting checkpoint: {checkpoint_path}")
    print(f"Device            : {device}")
    print(f"Batch size        : {batch_size}")
    print(f"Learning rate     : {lr}")
    print(f"Label smoothing   : {smoothing}")
    print(f"Max epochs        : {epochs} | Early-stop patience: {patience}")
    print("-" * 70)

    # 1. Data
    config = DatasetConfig(
        data_dir=data_dir,
        val_split=val_split,
        batch_size=batch_size,
        seed=42,
        num_workers=0,
    )
    models_dir = os.path.dirname(os.path.abspath(save_path))
    os.makedirs(models_dir, exist_ok=True)
    classes_save_path = os.path.join(models_dir, "classes.json")

    print("[1/5] Loading dataset...")
    train_loader, val_loader, class_names = prepare_dataloaders(
        config=config,
        classes_save_path=classes_save_path,
    )
    num_classes = len(class_names)
    print(f"  -> {num_classes} classes | Train batches: {len(train_loader)} | Val batches: {len(val_loader)}")

    # 2. Model: load current best, keep backbone unfrozen
    print("[2/5] Loading checkpoint and preparing model...")
    model, loaded_classes, meta = AgroDiseaseClassifier.load_from_checkpoint(
        filepath=checkpoint_path,
        map_location=device,
    )
    model.to(device)

    # Ensure backbone + head are trainable
    model.unfreeze_backbone(freeze=False)
    for param in model.backbone.classifier.parameters():
        param.requires_grad = True

    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"  -> Trainable: {trainable_params:,} / {total_params:,}")
    baseline_val_acc = meta.get("val_acc", 0.0) if meta else 0.0
    print(f"  -> Baseline val acc to beat: {baseline_val_acc*100:.2f}%")

    # 3. Criterion / Optimizer / Scheduler
    criterion = LabelSmoothingCrossEntropy(smoothing=smoothing, num_classes=num_classes)
    optimizer = AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr, weight_decay=1e-4)
    scheduler = ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=3, min_lr=1e-7)
    early_stop = EarlyStopping(patience=patience, min_delta=1e-4)

    best_val_acc = baseline_val_acc
    best_val_loss = float("inf")
    training_history = []
    start_time = time.time()

    print("[3/5] Training loop...")
    for epoch in range(1, epochs + 1):
        epoch_start = time.time()
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for images, targets in train_loader:
            images = images.to(device)
            targets = targets.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = outputs.max(1)
            total += targets.size(0)
            correct += predicted.eq(targets).sum().item()

        train_acc = correct / max(total, 1)
        train_loss = running_loss / max(total, 1)

        # Validation
        val_loss, val_metrics = evaluate_model(
            model=model,
            dataloader=val_loader,
            criterion=criterion,
            device=device,
            class_names=class_names,
        )
        val_acc = val_metrics["accuracy"]
        duration = time.time() - epoch_start

        # LR scheduler step on val loss
        scheduler.step(val_loss)
        current_lr = optimizer.param_groups[0]["lr"]

        print(
            f"Epoch [{epoch:2d}/{epochs}] ({duration:.1f}s) - "
            f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc*100:5.2f}% | "
            f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc*100:5.2f}% (F1: {val_metrics['macro_f1']:.4f}) | LR: {current_lr:.2e}"
        )

        record = {
            "epoch": epoch,
            "train_loss": round(train_loss, 4),
            "train_acc": round(train_acc, 4),
            "val_loss": round(val_loss, 4),
            "val_acc": round(val_acc, 4),
            "macro_f1": val_metrics["macro_f1"],
            "lr": current_lr,
        }
        training_history.append(record)

        # Save best by validation accuracy
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_val_loss = val_loss
            print(f"  * New best val acc: {best_val_acc*100:.2f}%. Saving to {save_path}")
            model.save_checkpoint(
                filepath=save_path,
                class_names=class_names,
                epoch=epoch,
                val_acc=val_acc,
                val_loss=val_loss,
                extra_metadata={
                    "history": training_history,
                    "num_classes": num_classes,
                    "model_architecture": "MobileNetV3-Small (best-trained)",
                    "baseline_val_acc": baseline_val_acc,
                    "label_smoothing": smoothing,
                },
            )

        # Early stopping check
        if early_stop.step(val_loss):
            print(f"  -> Early stopping triggered (no val loss improvement for {patience} epochs).")
            break

    # 4. Final evaluation
    print("\n" + "=" * 70)
    print(" Final Evaluation with Best-Trained Checkpoint")
    print("=" * 70)
    best_model, _, _ = AgroDiseaseClassifier.load_from_checkpoint(save_path, map_location=device)
    val_loss, final_metrics = evaluate_model(
        model=best_model,
        dataloader=val_loader,
        criterion=criterion,
        device=device,
        class_names=class_names,
    )

    print(f"Top-1 Accuracy : {final_metrics['accuracy']*100:.2f}%")
    print(f"Top-3 Accuracy : {final_metrics.get('top_3_accuracy', 0.0)*100:.2f}%")
    print(f"Macro-F1 Score : {final_metrics['macro_f1']:.4f}")
    print(f"Validation Loss: {final_metrics['loss']:.4f}")

    print("\nPer-Class Performance:")
    print(f"  {'Class Name':<34} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10} | {'Support':<8}")
    print("  " + "-" * 80)
    for cname, stats in final_metrics["per_class"].items():
        print(
            f"  {cname:<34} | {stats['precision']:<10.4f} | {stats['recall']:<10.4f} | "
            f"{stats['f1_score']:<10.4f} | {stats['support']:<8}"
        )

    metrics_save_path = os.path.join(models_dir, "metrics_report.json")
    with open(metrics_save_path, "w", encoding="utf-8") as f:
        json.dump(final_metrics, f, indent=2)
    print(f"\nSaved metrics to: {metrics_save_path}")

    total_duration = time.time() - start_time
    print("=" * 70)
    print(f"Best-training complete in {total_duration:.1f}s. Best Val Accuracy: {best_val_acc*100:.2f}%")
    print(f"Saved checkpoint: {save_path}")
    print("=" * 70)

    return {
        "best_val_acc": best_val_acc,
        "classes": class_names,
        "save_path": save_path,
        "metrics": final_metrics,
        "history": training_history,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AgroAI Best-Training for Crop Disease Classification")
    parser.add_argument("--data-dir", type=str, default="backend/data", help="Path to dataset root folder")
    parser.add_argument("--checkpoint", type=str, default="backend/models/best_model.pth", help="Starting checkpoint path")
    parser.add_argument("--save-path", type=str, default="backend/models/best_model.pth", help="Output checkpoint path")
    parser.add_argument("--epochs", type=int, default=15, help="Max training epochs")
    parser.add_argument("--batch-size", type=int, default=16, help="Batch size")
    parser.add_argument("--lr", type=float, default=2e-5, help="Starting learning rate")
    parser.add_argument("--val-split", type=float, default=0.20, help="Validation split ratio")
    parser.add_argument("--device", type=str, default="cpu", help="Device (cpu or cuda)")
    parser.add_argument("--smoothing", type=float, default=0.1, help="Label smoothing factor")
    parser.add_argument("--patience", type=int, default=5, help="Early stopping patience")
    args = parser.parse_args()

    train_best(
        data_dir=args.data_dir,
        checkpoint_path=args.checkpoint,
        save_path=args.save_path,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        val_split=args.val_split,
        device=args.device,
        smoothing=args.smoothing,
        patience=args.patience,
    )
