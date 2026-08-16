"""
Model Evaluation Module for Customer Churn Classifiers.

Computes comprehensive metrics (Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix)
and generates evaluation plots (ROC curves, PR curves, Confusion Matrices).
Saves output metrics to reports/model_metrics.json and plots to reports/figures/.
"""

import os
from typing import Dict, Any, List
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    precision_recall_curve
)
from ml.utils import get_project_root, save_json

def evaluate_churn_models(
    models_dict: Dict[str, Any],
    X_test: pd.DataFrame,
    y_test: pd.Series,
    output_dir: str = "reports"
) -> Dict[str, Any]:
    """
    Evaluate all trained churn models on held-out test data.

    Parameters:
    -----------
    models_dict : Dict[str, Any]
        Dictionary mapping model names (e.g., 'Logistic Regression') to fitted pipeline objects.
    X_test : pd.DataFrame
        Test features.
    y_test : pd.Series
        True target labels.
    output_dir : str
        Base directory for reports output.

    Returns:
    --------
    Dict[str, Any] evaluation metrics per model.
    """
    root_dir = get_project_root()
    figures_dir = os.path.join(root_dir, output_dir, "figures")
    os.makedirs(figures_dir, exist_ok=True)
    metrics_path = os.path.join(root_dir, output_dir, "model_metrics.json")

    results = {}
    curves_data = {}

    print("\n" + "=" * 60)
    print("CHURN MODEL EVALUATION SUMMARY")
    print("=" * 60)

    for name, model in models_dict.items():
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc = roc_auc_score(y_test, y_prob)
        cm = confusion_matrix(y_test, y_pred).tolist()

        fpr, tpr, _ = roc_curve(y_test, y_prob)
        precision, recall_curve_vals, _ = precision_recall_curve(y_test, y_prob)

        curves_data[name] = {
            "fpr": fpr, "tpr": tpr,
            "precision": precision, "recall": recall_curve_vals,
            "auc": auc
        }

        results[name] = {
            "accuracy": float(round(acc, 4)),
            "precision": float(round(prec, 4)),
            "recall": float(round(rec, 4)),
            "f1_score": float(round(f1, 4)),
            "roc_auc": float(round(auc, 4)),
            "confusion_matrix": cm,
            "classification_report": classification_report(y_test, y_pred, output_dict=True)
        }

        print(f"\n[{name}]")
        print(f"  Accuracy:  {acc:.4f}")
        print(f"  Precision: {prec:.4f}")
        print(f"  Recall:    {rec:.4f}")
        print(f"  F1 Score:  {f1:.4f}")
        print(f"  ROC-AUC:   {auc:.4f}")

    # 1. ROC Curves Plot
    plt.figure(figsize=(8, 6))
    for name, data in curves_data.items():
        plt.plot(data["fpr"], data["tpr"], label=f"{name} (AUC = {data['auc']:.4f})", linewidth=2)
    plt.plot([0, 1], [0, 1], "k--", label="Random Chance (AUC = 0.5000)")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curves Comparison - Churn Classifiers")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "roc_curves.png"), dpi=300)
    plt.close()

    # 2. Precision-Recall Curves Plot
    plt.figure(figsize=(8, 6))
    for name, data in curves_data.items():
        plt.plot(data["recall"], data["precision"], label=f"{name}", linewidth=2)
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Precision-Recall Curves Comparison")
    plt.legend(loc="lower left")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "pr_curves.png"), dpi=300)
    plt.close()

    # 3. Confusion Matrix Grid Plot
    num_models = len(models_dict)
    fig, axes = plt.subplots(1, num_models, figsize=(5 * num_models, 4.5))
    if num_models == 1:
        axes = [axes]

    for idx, (name, res) in enumerate(results.items()):
        cm_arr = np.array(res["confusion_matrix"])
        sns.heatmap(cm_arr, annot=True, fmt="d", cmap="Blues", ax=axes[idx], cbar=False,
                    xticklabels=["Retained", "Churned"], yticklabels=["Retained", "Churned"])
        axes[idx].set_title(f"{name}\nConfusion Matrix")
        axes[idx].set_xlabel("Predicted Label")
        axes[idx].set_ylabel("True Label")

    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "confusion_matrices.png"), dpi=300)
    plt.close()

    # Save metrics JSON
    save_json(results, metrics_path)
    print(f"\nSaved evaluation metrics to '{metrics_path}'")
    print(f"Saved evaluation plots (ROC, PR, Confusion Matrices) to '{figures_dir}'")

    return results
