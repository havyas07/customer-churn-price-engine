"""
Pricing & Churn Interaction Simulation Module.

Provides reusable simulation logic for:
1. Product price elasticity demand & revenue forecasting under price changes (-30% to +30%).
2. Revenue-maximizing price optimization subject to business constraints.
3. Customer churn impact modeling using the trained churn classifier.
"""

import os
from typing import Dict, Any, List, Optional, Tuple
import joblib
import numpy as np
import pandas as pd

from ml.utils import get_project_root, categorize_risk, DEFAULT_RISK_THRESHOLDS

class PricingSimulator:
    """Pricing and Churn Interaction Simulation Engine."""

    def __init__(
        self,
        elasticity_model_path: str = "models/elasticity_model.joblib",
        churn_model_path: str = "models/churn_model.joblib",
        products_path: str = "data/products.csv",
        customers_path: str = "data/customers.csv"
    ):
        root_dir = get_project_root()
        abs_ela_path = os.path.join(root_dir, elasticity_model_path)
        abs_churn_path = os.path.join(root_dir, churn_model_path)
        abs_prod_path = os.path.join(root_dir, products_path)
        abs_cust_path = os.path.join(root_dir, customers_path)

        # Load elasticity artifact
        if not os.path.exists(abs_ela_path):
            raise FileNotFoundError(f"Elasticity model not found at '{abs_ela_path}'. Train models first.")
        self.elasticity_artifact = joblib.load(abs_ela_path)
        self.elasticity_estimates = pd.DataFrame(self.elasticity_artifact["estimates"])

        # Load churn pipeline
        if not os.path.exists(abs_churn_path):
            raise FileNotFoundError(f"Churn model not found at '{abs_churn_path}'. Train models first.")
        self.churn_pipeline = joblib.load(abs_churn_path)

        # Load catalog & customer data
        self.products_df = pd.read_csv(abs_prod_path)
        self.customers_df = pd.read_csv(abs_cust_path)

    def simulate_product_price_change(
        self,
        product_id: str,
        price_change_pct: float
    ) -> Dict[str, Any]:
        """
        Simulate demand and revenue impact for a product given a price change %.

        Parameters:
        -----------
        product_id : str
            ID of the target product (e.g., 'PROD_001')
        price_change_pct : float
            Price change percentage (e.g. -20.0 for -20%, +15.0 for +15%)

        Returns:
        --------
        Dict with baseline and projected price, quantity, revenue, and elasticity metrics.
        """
        if price_change_pct < -50.0 or price_change_pct > 100.0:
            raise ValueError(f"Extreme price change pct ({price_change_pct}%) outside supported range (-50% to +100%).")

        prod_row = self.products_df[self.products_df["product_id"] == product_id]
        if prod_row.empty:
            raise ValueError(f"Product ID '{product_id}' not found in catalog.")

        base_price = float(prod_row["base_price"].values[0])
        base_demand = float(prod_row["base_demand"].values[0])
        category = str(prod_row["product_category"].values[0])

        est_row = self.elasticity_estimates[self.elasticity_estimates["product_id"] == product_id]
        if est_row.empty:
            raise ValueError(f"Elasticity estimate for '{product_id}' not found.")

        estimated_elasticity = float(est_row["estimated_elasticity"].values[0])
        elasticity_category = str(est_row["elasticity_category"].values[0])

        # New Price
        new_price = round(base_price * (1.0 + price_change_pct / 100.0), 2)
        price_ratio = new_price / base_price

        # Constant elasticity demand: Q_new = Q_base * (P_new / P_base)^E
        projected_quantity = max(1.0, round(base_demand * (price_ratio ** estimated_elasticity)))

        base_revenue = round(base_price * base_demand, 2)
        projected_revenue = round(new_price * projected_quantity, 2)

        demand_change_pct = round(((projected_quantity - base_demand) / base_demand) * 100.0, 2)
        revenue_change_pct = round(((projected_revenue - base_revenue) / base_revenue) * 100.0, 2)

        return {
            "product_id": product_id,
            "product_category": category,
            "estimated_elasticity": estimated_elasticity,
            "elasticity_category": elasticity_category,
            "price_change_pct": price_change_pct,
            "base_price": base_price,
            "new_price": new_price,
            "base_demand": base_demand,
            "projected_demand": projected_quantity,
            "demand_change_pct": demand_change_pct,
            "base_revenue": base_revenue,
            "projected_revenue": projected_revenue,
            "revenue_change_pct": revenue_change_pct
        }

    def run_what_if_scenarios(
        self,
        product_id: str,
        scenarios: Optional[List[float]] = None
    ) -> pd.DataFrame:
        """Run what-if simulation grid across standard price change percentages."""
        if scenarios is None:
            scenarios = [-20.0, -10.0, -5.0, 0.0, 5.0, 10.0, 20.0]

        results = [self.simulate_product_price_change(product_id, pct) for pct in scenarios]
        return pd.DataFrame(results)

    def find_revenue_maximizing_price(
        self,
        product_id: str,
        search_range: Tuple[float, float] = (-30.0, 30.0),
        step: float = 1.0
    ) -> Dict[str, Any]:
        """
        Find revenue maximizing price within configurable business bounds.

        Distinguishes mathematical optimum from business recommendation constraints.
        """
        min_pct, max_pct = search_range
        pct_grid = np.arange(min_pct, max_pct + step, step)

        best_sim = None
        max_rev = -1.0

        for pct in pct_grid:
            sim = self.simulate_product_price_change(product_id, round(float(pct), 2))
            if sim["projected_revenue"] > max_rev:
                max_rev = sim["projected_revenue"]
                best_sim = sim

        best_sim["optimization_search_range"] = search_range
        best_sim["business_note"] = (
            f"Mathematical revenue optimum within [{min_pct}%, +{max_pct}%] is a {best_sim['price_change_pct']}% price change. "
            "Consider customer churn impact and brand positioning before applying extreme price shifts."
        )
        return best_sim

    def simulate_churn_impact(
        self,
        price_change_pct: float,
        target_customers: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """
        Derive expected customer churn rate shift under proposed price change.
        """
        if target_customers is None:
            target_customers = self.customers_df.copy()
        else:
            target_customers = target_customers.copy()

        X_base = target_customers.drop(columns=["customer_id", "churned"], errors="ignore")

        # Baseline churn probabilities
        base_probs = self.churn_pipeline.predict_proba(X_base)[:, 1]

        # Simulated churn probabilities under price change
        X_sim = X_base.copy()
        X_sim["price_change_pct"] = price_change_pct

        sim_probs = self.churn_pipeline.predict_proba(X_sim)[:, 1]

        base_churn_rate = float(np.mean(base_probs))
        sim_churn_rate = float(np.mean(sim_probs))
        net_churn_change = float(round(sim_churn_rate - base_churn_rate, 4))

        # Risk level distribution before vs after
        base_risks = [categorize_risk(p) for p in base_probs]
        sim_risks = [categorize_risk(p) for p in sim_probs]

        base_risk_counts = pd.Series(base_risks).value_counts().to_dict()
        sim_risk_counts = pd.Series(sim_risks).value_counts().to_dict()

        return {
            "price_change_pct": price_change_pct,
            "num_customers_simulated": len(target_customers),
            "baseline_predicted_churn_rate": float(round(base_churn_rate, 4)),
            "simulated_predicted_churn_rate": float(round(sim_churn_rate, 4)),
            "net_churn_rate_change_pct_points": float(round(net_churn_change * 100.0, 2)),
            "baseline_risk_counts": base_risk_counts,
            "simulated_risk_counts": sim_risk_counts
        }

    def simulate_joint_pricing_and_churn(
        self,
        product_id: str,
        price_change_pct: float
    ) -> Dict[str, Any]:
        """Combined simulation returning product demand/revenue forecast AND customer churn impact."""
        prod_sim = self.simulate_product_price_change(product_id, price_change_pct)
        churn_sim = self.simulate_churn_impact(price_change_pct)

        return {
            "product_simulation": prod_sim,
            "churn_impact_simulation": churn_sim,
            "executive_summary": (
                f"For product '{product_id}', a {price_change_pct}% price change yields "
                f"${prod_sim['projected_revenue']:,} projected revenue ({prod_sim['revenue_change_pct']}% shift). "
                f"Aggregate customer churn rate is projected to shift from {churn_sim['baseline_predicted_churn_rate']:.1%} "
                f"to {churn_sim['simulated_predicted_churn_rate']:.1%} ({churn_sim['net_churn_rate_change_pct_points']:+.2f} percentage points)."
            )
        }

if __name__ == "__main__":
    sim = PricingSimulator()
    print("Testing Product Pricing Simulation for 'PROD_001' (+10% price change):")
    res = sim.simulate_joint_pricing_and_churn("PROD_001", 10.0)
    print(res["executive_summary"])

    print("\nWhat-If Scenarios Grid for 'PROD_001':")
    grid = sim.run_what_if_scenarios("PROD_001")
    print(grid[["price_change_pct", "new_price", "projected_demand", "projected_revenue", "revenue_change_pct"]].to_string(index=False))
