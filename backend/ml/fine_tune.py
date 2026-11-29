"""AgroAI Fine-Tuning Pipeline: Unfreeze MobileNetV3-Small backbone + lower LR.

Loads the best baseline checkpoint, unfreezes the feature extractor, and
continues training with a smaller learning rate to refine class boundaries —
especially for visually similar tomato/potato disease classes.
"""

import os
import sys
import time
import json
import argparse
from typing import Dict, Any

import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.app.ai.model import AgroDiseaseClassifier
from backend.ml.dataset import DatasetConfig, prepare_dataloaders
from backend.ml.evaluate import evaluate_model


def fine_tune(
    data_dir: str,
    checkpoint_path: str = "backend/models/best_model.pth",
    save_path: str = "backend/models/best_model.pth",
    epochs: int = 6,
    batch_size: int = 16,
    lr: float = 5e-5,
    val_split: float = 0.20,
    device: str = "cpu",
) -> Dict[str, Any]:
    print("=" * 65)
    print(" AgroAI Fine-Tuning: Unfreeze Backbone + Lower LR")
    print("=" * 65)
    print(f"Dataset directory : {data_dir}")
    print(f"Starting checkpoint: {checkpoint_path}")
    print(f"Device            : {device}")
    print(f"Batch size        : {batch_size}")
    print(f"Fine-tune LR      : {lr}")
    print(f"Target epochs     : {epochs}")
    print("-" * 65)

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

    print("[1/4] Loading dataset and class labels...")
    train_loader, val_loader, class_names = prepare_dataloaders(
        config=config,
        classes_save_path=classes_save_path,
    )
    num_classes = len(class_names)
    print(f"  -> {num_classes} classes | Train batches: {len(train_loader)} | Val batches: {len(val_loader)}")

    # 2. Model: load best baseline, unfreeze backbone
    print("[2/4] Loading checkpoint and unfreezing backbone...")
    model, loaded_classes, meta = AgroDiseaseClassifier.load_from_checkpoint(
        filepath=checkpoint_path,
        map_location=device,
    )
    model.to(device)

    model.unfreeze_backbone()  # added helper; falls back gracefully
    # ensure head stays trainable
    for param in model.backbone.classifier.parameters():
        param.requires_grad = True

    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"  -> Trainable: {trainable_params:,} / {total_params:,} (unfrozen)")

    # 3. Optimizer / scheduler / criterion
    criterion = nn.CrossEntropyLoss()
    optimizer = AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr, weight_decay=1e-4)
    scheduler = CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-7)

    best_val_acc = meta.get("val_acc", 0.0) if meta else 0.0
    print(f"  -> Baseline best val acc to beat: {best_val_acc*100:.2f}%")

    training_history = []
    start_time = time.time()

    print("[3/4] Fine-tuning loop...")
    for epoch in range(1, epochs + 1):
        epoch_start = time.time()
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for batch_idx, (images, targets) in enumerate(train_loader, 1):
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

        scheduler.step()

        train_acc = correct / max(total, 1)
        train_loss = running_loss / max(total, 1)

        val_loss, val_metrics = evaluate_model(
            model=model,
            dataloader=val_loader,
            criterion=criterion,
            device=device,
            class_names=class_names,
        )
        val_acc = val_metrics["accuracy"]
        duration = time.time() - epoch_start

        print(
            f"Epoch [{epoch}/{epochs}] ({duration:.1f}s) - "
            f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc*100:.2f}% | "
            f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc*100:.2f}% (Macro F1: {val_metrics['macro_f1']:.4f})"
        )

        record = {
            "epoch": epoch,
            "train_loss": round(train_loss, 4),
            "train_acc": round(train_acc, 4),
            "val_loss": round(val_loss, 4),
            "val_acc": round(val_acc, 4),
            "macro_f1": val_metrics["macro_f1"],
        }
        training_history.append(record)

        if val_acc > best_val_acc:
            best_val_acc = val_acc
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
                    "model_architecture": "MobileNetV3-Small (fine-tuned)",
                    "baseline_checkpoint": checkpoint_path,
                },
            )

    # 4. Final evaluation
    print("\n" + "=" * 65)
    print(" Final Evaluation with Fine-Tuned Best Checkpoint")
    print("=" * 65)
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
    print("=" * 65)
    print(f"Fine-tuning complete in {total_duration:.1f}s. Best Val Accuracy: {best_val_acc*100:.2f}%")
    print(f"Saved checkpoint: {save_path}")
    print("=" * 65)

    return {
        "best_val_acc": best_val_acc,
        "classes": class_names,
        "save_path": save_path,
        "metrics": final_metrics,
        "history": training_history,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AgroAI Fine-Tuning for Crop Disease Classification")
    parser.add_argument("--data-dir", type=str, default="backend/data", help="Path to dataset root folder")
    parser.add_argument("--checkpoint", type=str, default="backend/models/best_model.pth", help="Baseline checkpoint path")
    parser.add_argument("--save-path", type=str, default="backend/models/best_model.pth", help="Output checkpoint path")
    parser.add_argument("--epochs", type=int, default=6, help="Fine-tuning epochs")
    parser.add_argument("--batch-size", type=int, default=16, help="Batch size")
    parser.add_argument("--lr", type=float, default=5e-5, help="Fine-tuning learning rate")
    parser.add_argument("--val-split", type=float, default=0.20, help="Validation split ratio")
    parser.add_argument("--device", type=str, default="cpu", help="Device (cpu or cuda)")
    args = parser.parse_args()

    fine_tune(
        data_dir=args.data_dir,
        checkpoint_path=args.checkpoint,
        save_path=args.save_path,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        val_split=args.val_split,
        device=args.device,
    )
