import streamlit as st
from random import random
from dotenv import load_dotenv
load_dotenv()
from agents.utils import load_polymarket_index, load_polymarket_cluster, get_price_at, evaluate_bet
st.title("Polymarkets Demo")
st.write("Welcome to the Polymarkets Demo using Agentics!")
import secrets
st.session_state.clusters, st.session_state.bet_prices = load_polymarket_index()
if "cluster" not in st.session_state:
    st.session_state.cluster = None


import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


def prep_timeseries(df: pd.DataFrame, series_name: str,
                    time_col_name: str = "time", value_col_name: str = "value") -> pd.DataFrame:
    """
    Normalizes an input dataframe into columns: [time, value, series]
    Accepts either 2 columns [timestamp, value] or 3 columns [idx, timestamp, value].
    Parses time to UTC and drops invalid rows.
    """
    if df.shape[1] == 3:
        df = df.iloc[:, 1:]  # drop the first col (row index)
    elif df.shape[1] == 2:
        df = df.copy()
    else:
        raise ValueError("Each dataframe must have 2 or 3 columns: [idx?], timestamp, value")

    df.columns = [time_col_name, value_col_name]
    df[time_col_name] = pd.to_datetime(df[time_col_name], utc=True, errors="coerce")
    df = df.dropna(subset=[time_col_name, value_col_name]).sort_values(time_col_name)
    df["series"] = series_name
    return df[[time_col_name, value_col_name, "series"]]

def plot_two_timeseries(
    df_a: pd.DataFrame,
    df_b: pd.DataFrame,
    name_a: str = "Series A",
    name_b: str = "Series B",
    close_a: str | pd.Timestamp | None = None,
    close_b: str | pd.Timestamp | None = None
):
    """
    Plots two time series dataframes on the same chart, with optional closing timestamps.
    Each dataframe should have either 2 columns [timestamp, value] or 3 columns [idx, timestamp, value].
    """

    def prep_timeseries(df, series_name):
        if df.shape[1] == 3:
            df.columns = ["_row", "time", "value"]
            df = df.drop(columns=["_row"])
        elif df.shape[1] == 2:
            df.columns = ["time", "value"]
        else:
            raise ValueError("Expected 2 or 3 columns per series.")
        df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
        df = df.dropna(subset=["time"]).sort_values("time")
        df["series"] = series_name
        return df[["time", "value", "series"]]

    def to_utc(ts):
        if ts is None:
            return None
        if isinstance(ts, pd.Timestamp):
            return ts.tz_convert("UTC") if ts.tzinfo else ts.tz_localize("UTC")
        return pd.to_datetime(ts, utc=True, errors="coerce")

    # Prepare data
    ts_a = prep_timeseries(df_a, name_a)
    ts_b = prep_timeseries(df_b, name_b)
    long_df = pd.concat([ts_a, ts_b], ignore_index=True).sort_values("time")
    
    # Build chart
    fig = px.line(
        long_df,
        x="time",
        y="value",
        color="series",
        title="Bet Values Over Time",
        labels={"time": "Time", "value": "Dollar Amount", "series": "Series"},
    )
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10), hovermode="x unified",showlegend=False)
    fig.update_yaxes(rangemode="tozero")  # keep y-axis anchored to 0

    #fig.update_layout(hovermode="x unified", margin=dict(l=10, r=10, t=50, b=10))

    # Add closing lines if provided
    first = True
    for name, ts in [(name_a, close_a), (name_b, close_b)]:
        if ts is not None:
            tclose = to_utc(ts)
            if pd.notna(tclose):
                fig.add_vline(x=tclose, line_width=2, line_dash="dot", line_color="red" if first else "blue", opacity=0.6)
                fig.add_annotation(
                    x=tclose,
                    y=1.02,
                    xref="x",
                    yref="paper",
                    text=f"{name} closes<br>{tclose.strftime('%Y-%m-%d %H:%M UTC')}",
                    showarrow=False,
                    font=dict(size=11),
                    bgcolor="rgba(0,0,0,0.05)",
                    bordercolor="black",
                    borderwidth=1,
                )
        first = False

    return fig


def print_price_chart(df: pd.DataFrame):
    if df.shape[1] == 3:
        df.columns = ["_row", "block_hour", "priceY"]
        df = df.drop(columns=["_row"])
    elif df.shape[1] == 2:
        df.columns = ["block_hour", "priceY"]
    else:
        raise ValueError("Expected df to have 2 or 3 columns: [index?], timestamp, value")

    # Parse timestamps
    df["block_hour"] = pd.to_datetime(df["block_hour"], utc=True, errors="coerce")

    # Drop bad rows and sort by time
    df = df.dropna(subset=["block_hour"]).sort_values("block_hour")

    fig = px.line(
        df,
        x="block_hour",
        y="priceY",
        title="Bet Price Over Time",
        labels={"block_hour": "Time", "priceY": "Price"},
    )

    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10), hovermode="x unified")
    fig.update_yaxes(rangemode="tozero")  # keep y-axis anchored to 0

    st.plotly_chart(fig, use_container_width=True)


with st.form("polymarket_form"):
    cluster_name = st.selectbox("cluster_name", options=st.session_state.clusters)
    #load_cluster = st.form_submit_button("Load Cluster")
    evaluate_all_clusters = st.form_submit_button("Evaluate All Clusters")   


# if load_cluster:
#     st.session_state.cluster, st.session_state.cluster_prices = load_polymarket_cluster(cluster_name)
#     st.write(f"Loaded cluster: {cluster_name} with {len(st.session_state.cluster)} relations.")


if evaluate_all_clusters:
    st.session_state.clusters
    total_gain= 0
    total_questions = 0
    for cluster_name in st.session_state.clusters:
        st.write(f"Evaluating cluster: {cluster_name}")
        bet_cluster, selected_cluster_prices = load_polymarket_cluster(cluster_name)

        for selected_bet_cluster in bet_cluster:
            
           
        
                prices_i = selected_cluster_prices[selected_bet_cluster.condition_id_i].to_dataframe()
                prices_j = selected_cluster_prices[selected_bet_cluster.condition_id_j].to_dataframe()
                gain, output = evaluate_bet(selected_bet_cluster, prices_j, cutoff_th=0.05)
                if gain is None:
                    continue
                total_gain += gain
                total_questions +=1  
                st.write("----------------------------------")
                st.markdown(output,unsafe_allow_html=True)
                st.plotly_chart(plot_two_timeseries(prices_i, prices_j,
                                    name_a="cause",
                                    name_b="effect",
                                    close_a=selected_bet_cluster.resolved_on_timestamp_i,
                                    close_b=selected_bet_cluster.resolved_on_timestamp_j),
                                key = str(secrets.token_hex(16) ),
                                )
                
                
    st.write(f"gain %: {total_gain /total_questions *100 } over {total_questions} questions")   
                
            