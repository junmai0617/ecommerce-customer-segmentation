"""Step 1: load raw CSV once, clean, save compact parquet/pickle for fast analysis."""
import pandas as pd, sys
RAW = sys.argv[1]
OUT = sys.argv[2]
df = pd.read_csv(RAW, usecols=["Date","PricePerUnit","Quantity","DeliveryState","ProductISBN","ProductCategory","CustomerID"],
                 dtype={"DeliveryState":"category","ProductCategory":"category","CustomerID":"category","ProductISBN":"string"})
df["Date"] = pd.to_datetime(df["Date"])
df["Revenue"] = df["PricePerUnit"] * df["Quantity"]
df.to_pickle(OUT)
print(df.shape, df.memory_usage(deep=True).sum()/1e6, "MB")
