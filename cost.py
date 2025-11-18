import streamlit as st
import pandas as pd

st.set_page_config(page_title="Simple Costing App", layout="wide")

# ---------- Helpers ----------
def init_state():
    if "metals" not in st.session_state:
        st.session_state.metals = pd.DataFrame(
            [
                {"Metal Type": "Brass", "Deduction %": 0.03, "Base Rate per kg": 600.0, "Density (g/cc)": 8.5},
                {"Metal Type": "Copper", "Deduction %": 0.02, "Base Rate per kg": 700.0, "Density (g/cc)": 8.96},
                {"Metal Type": "Steel", "Deduction %": 0.01, "Base Rate per kg": 90.0, "Density (g/cc)": 7.85},
            ]
        )
    if "components" not in st.session_state:
        st.session_state.components = pd.DataFrame(
            columns=[
                "Component Name",
                "Metal Type",
                "Gross Weight (g)",
                "Margin %",
                "Other Cost (₹)",
            ]
        )
    if "stock" not in st.session_state:
        st.session_state.stock = pd.DataFrame(
            [
                {"Metal Type": "Brass", "Stock Gross Weight (g)": 0.0},
                {"Metal Type": "Copper", "Stock Gross Weight (g)": 0.0},
                {"Metal Type": "Steel", "Stock Gross Weight (g)": 0.0},
            ]
        )

init_state()

# ---------- Sidebar navigation ----------
page = st.sidebar.radio(
    "Go to",
    ["Metals", "Components", "Stock", "Costing Summary"],
)

st.sidebar.markdown("---")
st.sidebar.caption("This example app is simple, open-source and fully editable.")

# ---------- Metals page ----------
if page == "Metals":
    st.title("Metals Master")
    st.write("Add or edit metal types, deduction %, base rate, and density.")

    edited = st.data_editor(
        st.session_state.metals,
        num_rows="dynamic",
        use_container_width=True,
        key="metals_editor",
    )
    st.session_state.metals = edited

# ---------- Components page ----------
elif page == "Components":
    st.title("Components")
    st.write("List your components, choose metal, and enter gross weight etc.")

    # Show current metal list
    metal_options = st.session_state.metals["Metal Type"].dropna().unique().tolist()
    st.caption(f"Available metals: {', '.join(metal_options) if metal_options else 'None yet'}")

    edited = st.data_editor(
        st.session_state.components,
        num_rows="dynamic",
        use_container_width=True,
        key="components_editor",
    )
    st.session_state.components = edited

# ---------- Stock page ----------
elif page == "Stock":
    st.title("Metal Stock")
    st.write("Enter gross stock weight (g) available for each metal.")

    # Ensure all metals exist in stock table
    metals = st.session_state.metals["Metal Type"].dropna().unique().tolist()
    stock_df = st.session_state.stock.copy()

    for m in metals:
        if m not in stock_df["Metal Type"].values:
            stock_df = pd.concat(
                [stock_df, pd.DataFrame([{"Metal Type": m, "Stock Gross Weight (g)": 0.0}])],
                ignore_index=True,
            )

    # Remove metals that no longer exist
    stock_df = stock_df[stock_df["Metal Type"].isin(metals)]

    edited = st.data_editor(
        stock_df,
        num_rows="dynamic",
        use_container_width=True,
        key="stock_editor",
    )
    st.session_state.stock = edited

# ---------- Costing Summary page ----------
elif page == "Costing Summary":
    st.title("Costing & Metal Utilization Summary")

    metals = st.session_state.metals.rename(
        columns={
            "Deduction %": "Deduction",
            "Base Rate per kg": "BaseRate",
        }
    )
    comps = st.session_state.components.rename(
        columns={
            "Margin %": "Margin",
            "Gross Weight (g)": "GrossWeight",
            "Other Cost (₹)": "OtherCost",
        }
    )

    if comps.empty or metals.empty:
        st.warning("Please add some metals and components first.")
    else:
        df = comps.merge(metals[["Metal Type", "Deduction", "BaseRate"]], on="Metal Type", how="left")

        # Fill NaNs
        df["Deduction"].fillna(0.0, inplace=True)
        df["BaseRate"].fillna(0.0, inplace=True)
        df["GrossWeight"].fillna(0.0, inplace=True)
        df["Margin"].fillna(0.0, inplace=True)
        df["OtherCost"].fillna(0.0, inplace=True)

        # Calculations similar to your Excel
        df["Metal Deduction (g)"] = df["GrossWeight"] * df["Deduction"]
        df["Net Weight (g)"] = df["GrossWeight"] - df["Metal Deduction (g)"]
        df["Rate per g (₹)"] = df["BaseRate"] / 1000.0
        df["Material Cost (₹)"] = df["Net Weight (g)"] * df["Rate per g (₹)"]
        df["Subtotal (₹)"] = df["Material Cost (₹)"] + df["OtherCost"]
        df["Total Cost (₹)"] = df["Subtotal (₹)"] * (1.0 + df["Margin"])
        df["Selling Price (₹)"] = df["Total Cost (₹)"]

        st.subheader("Component Costing Detail")
        st.dataframe(
            df[
                [
                    "Component Name",
                    "Metal Type",
                    "GrossWeight",
                    "Net Weight (g)",
                    "Material Cost (₹)",
                    "OtherCost",
                    "Margin",
                    "Selling Price (₹)",
                ]
            ],
            use_container_width=True,
        )

        # Metal-wise summary vs stock
        stock_df = st.session_state.stock.rename(columns={"Stock Gross Weight (g)": "StockGross"})
        metal_summary = (
            df.groupby("Metal Type", dropna=True)
            .agg(
                Total_Gross_Used_g=("GrossWeight", "sum"),
                Total_Net_Used_g=("Net Weight (g)", "sum"),
                Avg_Net_per_Component_g=("Net Weight (g)", "mean"),
            )
            .reset_index()
        )

        metal_summary = metal_summary.merge(stock_df, on="Metal Type", how="left")
        metal_summary["StockGross"].fillna(0.0, inplace=True)
        metal_summary["Utilization_vs_Stock_%"] = metal_summary.apply(
            lambda row: (row["Total_Net_Used_g"] / row["StockGross"] * 100.0) if row["StockGross"] > 0 else 0.0,
            axis=1,
        )

        st.subheader("Metal Utilization vs Stock")
        st.dataframe(metal_summary, use_container_width=True)

        st.caption(
            "Utilization_vs_Stock_% = Total Net Used (g) / Stock Gross Weight (g) × 100."
        )