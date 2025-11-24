from dotenv import load_dotenv
load_dotenv()
from agentics.core.agentics import AG
import os

def load_polymarket_index(base_path="data"):
    print("Loading Polymarket Index:")
    clusters=set(os.listdir(os.path.join(base_path, "results")))
    bet_prices = set(os.listdir(os.path.join(base_path, "prices")))
    return clusters, bet_prices

def load_polymarket_cluster(cluster_name, base_path="data"):
    cluster = AG.from_csv(os.path.join(base_path, "results", cluster_name))
    bet_prices = set([relation.condition_id_i for relation in cluster] +  [relation.condition_id_j for relation in cluster])
    cluster_prices={}
    print("Loading prices:")
    for bet_price in bet_prices:
        print(".",end="")
        cluster_prices[bet_price] = AG.from_csv(os.path.join(base_path, "prices", bet_price+ "-prices.csv"))
    return cluster, cluster_prices  
import pandas as pd

import pandas as pd

def get_price_at(
    df: pd.DataFrame,
    ts,
    method: str = "after",
    *,
    enforce_final_filter: bool = True,
    final_cutoff: float = 0.01,  # keep only if last < cutoff or > 1-cutoff
) -> float | None:
    """
    Returns a price from df at/after ts (depending on method) or None if not found
    or filtered out by final-cutoff rule.

    df must have columns: ["block_hour", "priceY"].
    """
    if df is None or df.empty:
        return None
    if "block_hour" not in df.columns or "priceY" not in df.columns:
        raise ValueError("df must contain 'block_hour' and 'priceY' columns")

    # Normalize and sort
    d = df.copy()
    d["block_hour"] = pd.to_datetime(d["block_hour"], utc=True, errors="coerce")
    d = d.dropna(subset=["block_hour"]).sort_values("block_hour")

    # Safe last value extraction
    last_series = d["priceY"].dropna()
    last_val = float(last_series.iloc[-1]) if not last_series.empty else None

    # Optional filter: only accept series that end near 0 or 1
    if enforce_final_filter:
        if last_val is None:
            return None
        if not (last_val < final_cutoff or last_val > (1.0 - final_cutoff)):
            return None

    # Parse query timestamp
    ts = pd.to_datetime(ts, utc=True, errors="coerce")
    if ts is pd.NaT:
        return None

    if method == "exact":
        s = d.loc[d["block_hour"] == ts, "priceY"].dropna()
        return None if s.empty else float(s.iloc[0])

    elif method == "after":
        # First row strictly after ts
        future_df = d.loc[d["block_hour"] > ts]
        if future_df.empty:
            return None
        val = future_df.iloc[0]["priceY"]
        return None if pd.isna(val) else float(val)

    elif method == "nearest":
        # Optional convenience: closest timestamp
        idx = (d["block_hour"] - ts).abs().idxmin()
        val = d.loc[idx, "priceY"]
        return None if pd.isna(val) else float(val)

    else:
        raise ValueError(f"Unsupported method: {method}")

def evaluate_bet(selected_bet, prices_j, cutoff_th=0.02):
    t_i = pd.Timestamp(selected_bet.resolved_on_timestamp_i, tz="UTC")
    t_j = pd.Timestamp(selected_bet.resolved_on_timestamp_j, tz="UTC")
    gain = 0.0
    output=""
    if pd.notna(t_i) and pd.notna(t_j) and (t_j - t_i):

       
        output+=f"Cause: {selected_bet.question_i}\n\n"
        output+=f"Effect: {selected_bet.question_j}\n\n"
        output+=f"System Prediction (is same outcome?): {selected_bet.is_same_outcome}\n\n"
        output+=f"Rationale: {selected_bet.rationale}\n\n"
       
        price_j = get_price_at(prices_j,selected_bet.resolved_on_timestamp_i, method="after")
        if price_j == None: 
            output+=f"Skipping evaluation due to missing price at time {selected_bet.resolved_on_timestamp_i}\n"
            return None, output
        if (price_j > 1 - cutoff_th or price_j < cutoff_th):
            output+=f"Skipping evaluation due to extreme price: {price_j}\n"
            return None, None
        if (selected_bet.outcome_i == "no") and (selected_bet.outcome_j == "no") and  selected_bet.is_same_outcome == "True":
                gain += price_j
                print(f"Gain: {price_j}")
        if (selected_bet.outcome_i == "no") and (selected_bet.outcome_j == "no") and  (selected_bet.is_same_outcome == "False"):
                print("OK")
                gain += - price_j
                print(f"Gain: { - price_j}")
        elif (selected_bet.outcome_i == "yes") and (selected_bet.outcome_j == "yes") and  selected_bet.is_same_outcome == "True":
                gain += (1- price_j)
                print(f"Gain: {1- price_j}")
        elif (selected_bet.outcome_i == "no") and (selected_bet.outcome_j == "yes") and  selected_bet.is_same_outcome == "False":
                gain += (1- price_j)
                print(f"Gain: {1- price_j}")
        elif (selected_bet.outcome_i == "no") and (selected_bet.outcome_j == "yes") and  selected_bet.is_same_outcome == "True":
                gain += - (1 - price_j)
                print(f"Gain: {- (1 - price_j)}")
        elif (selected_bet.outcome_i == "yes") and (selected_bet.outcome_j == "no") and  selected_bet.is_same_outcome == "False":
                gain += price_j
                print(f"Gain: {price_j}")
        elif (selected_bet.outcome_i == "yes") and (selected_bet.outcome_j == "no") and  selected_bet.is_same_outcome == "True":
                gain +=  - price_j
                print(f"Gain: {- price_j}")
        elif (selected_bet.outcome_i == "yes") and (selected_bet.outcome_j == "yes") and  selected_bet.is_same_outcome == "False":
                gain +=   price_j -1
                print(f"Gain: {price_j -1}")
        if gain < 0:
            output += f'<p style="color:red;">Gain for this bet: {gain:.4f}</p>\n'
        else:
            output += f'Gain for this bet: {gain:.4f}\n'

        
        return gain, output
    else: return None, None