"""Entraîne et sauvegarde les modèles Sprint 4 (exécution headless)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.dl_utils import (
    MODELS_DIR,
    REPORTS_DIR,
    build_cnn1d,
    build_mlp,
    build_residual_mlp,
    compile_model,
    evaluate_keras_model,
    export_tflite,
    load_ml_comparison_metrics,
    permutation_importance_keras,
    prepare_dl_data,
    train_keras_model,
)
from src.train import NEEDS_REPAIR

EPOCHS = 100
BATCH_SIZE = 512


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    data = prepare_dl_data(test_size=0.2)
    results: dict = {}

    print("=== MLP baseline ===")
    mlp = build_mlp(data["input_dim"], dropout=0.3)
    compile_model(mlp, lr=1e-3, class_weight=data["class_weight"])
    train_keras_model(
        mlp,
        data,
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        validation_split=0.2,
    )
    mlp_metrics = evaluate_keras_model(mlp, data["X_val"], data["y_val"], data["label_encoder"])
    mlp.save(MODELS_DIR / "mlp_best_v1.keras")
    results["mlp_baseline"] = mlp_metrics
    print(f"  F1-Macro={mlp_metrics['f1_macro']:.4f}")

    print("=== Residual MLP ===")
    res = build_residual_mlp(data["input_dim"], dropout=0.3)
    compile_model(res, lr=1e-3, class_weight=data["class_weight"])
    train_keras_model(res, data, epochs=EPOCHS, batch_size=BATCH_SIZE, validation_split=None)
    res_metrics = evaluate_keras_model(res, data["X_val"], data["y_val"], data["label_encoder"])
    res.save(MODELS_DIR / "residual_mlp_v1.keras")
    results["residual_mlp"] = res_metrics
    print(f"  F1-Macro={res_metrics['f1_macro']:.4f}")

    print("=== 1D-CNN ===")
    cnn = build_cnn1d(data["input_dim"], dropout=0.3)
    compile_model(cnn, lr=1e-3, class_weight=data["class_weight"])
    train_keras_model(cnn, data, epochs=EPOCHS, batch_size=BATCH_SIZE, validation_split=None)
    cnn_metrics = evaluate_keras_model(cnn, data["X_val"], data["y_val"], data["label_encoder"])
    cnn.save(MODELS_DIR / "cnn1d_v1.keras")
    results["cnn1d"] = cnn_metrics
    print(f"  F1-Macro={cnn_metrics['f1_macro']:.4f}")

    print("=== Grid search (réduit pour exécution) ===")
    grid = {
        "dropout": [0.2, 0.3, 0.5],
        "lr": [1e-2, 1e-3, 1e-4],
        "batch_size": [256, 512, 1024],
    }
    best_score = -1.0
    best_cfg = {}
    best_model = None
    for dropout in grid["dropout"]:
        for lr in grid["lr"]:
            for bs in grid["batch_size"]:
                model = build_mlp(data["input_dim"], dropout=dropout, l2_reg=0.001)
                compile_model(model, lr=lr, class_weight=data["class_weight"], use_weighted_loss=True)
                train_keras_model(
                    model,
                    data,
                    epochs=EPOCHS,
                    batch_size=bs,
                    validation_split=None,
                    use_class_weight=False,
                    use_sample_weight=True,
                    verbose=0,
                )
                metrics = evaluate_keras_model(model, data["X_val"], data["y_val"], data["label_encoder"])
                if metrics["f1_macro"] > best_score:
                    best_score = metrics["f1_macro"]
                    best_cfg = {"dropout": dropout, "lr": lr, "batch_size": bs, "l2_reg": 0.001}
                    best_model = model
                print(f"  d={dropout} lr={lr} bs={bs} → F1={metrics['f1_macro']:.4f}")

    assert best_model is not None
    best_model.save(MODELS_DIR / "mlp_tuned_best_v1.keras")
    export_tflite(best_model, MODELS_DIR / "mlp_tuned_best_v1.tflite")
    results["tuned_best"] = {"config": best_cfg, "metrics": evaluate_keras_model(
        best_model, data["X_val"], data["y_val"], data["label_encoder"]
    )}

    print("=== L2 comparison ===")
    for l2 in [0.0, 0.001]:
        model = build_mlp(data["input_dim"], dropout=0.3, l2_reg=l2)
        compile_model(model, lr=1e-3, class_weight=data["class_weight"])
        train_keras_model(model, data, epochs=EPOCHS, batch_size=BATCH_SIZE, validation_split=None, verbose=0)
        m = evaluate_keras_model(model, data["X_val"], data["y_val"], data["label_encoder"])
        results[f"l2_{l2}"] = m
        print(f"  L2={l2} → F1={m['f1_macro']:.4f}")

    dl_comparison = pd.DataFrame(
        [
            {
                "architecture": k,
                "f1_macro": v["f1_macro"],
                "f1_needs_repair": v["f1_needs_repair"],
                "accuracy": v["accuracy"],
            }
            for k, v in results.items()
            if "f1_macro" in v
        ]
    )
    dl_comparison.to_csv(REPORTS_DIR / "sprint_04_dl_comparison.csv", index=False)

    ml_df = load_ml_comparison_metrics()
    if not ml_df.empty:
        ml_best = ml_df.sort_values("f1_macro", ascending=False).head(3)
        ml_best["type"] = "ML"
        dl_top = dl_comparison.sort_values("f1_macro", ascending=False).head(3)
        dl_top = dl_top.rename(columns={"architecture": "model"})
        dl_top["type"] = "DL"
        combined = pd.concat([ml_best, dl_top], ignore_index=True)
        combined.to_csv(REPORTS_DIR / "sprint_04_ml_vs_dl.csv", index=False)

    with open(REPORTS_DIR / "sprint_04_metrics.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("=== Permutation importance (top 15) ===")
    perm = permutation_importance_keras(
        best_model,
        data["X_val"][:2000],
        data["y_val"][:2000],
        data["feature_names"],
        n_repeats=3,
    )
    perm.head(15).to_csv(REPORTS_DIR / "sprint_04_perm_importance.csv", index=False)
    print("Done.")


if __name__ == "__main__":
    main()
