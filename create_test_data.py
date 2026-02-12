import pandas as pd
import numpy as np
import os

# Create a sample dataframe with 250 rows to test chunking (3 chunks of 100, 100, 50)
np.random.seed(42)
rows = 250

data = {
    "TransactionID": range(1, rows + 1),
    "Date": pd.date_range(start="2024-01-01", periods=rows, freq="D"),
    "Product": np.random.choice(["Widget A", "Widget B", "Widget C"], rows),
    "Category": np.random.choice(["Electronics", "Home", "Office"], rows),
    "Sales": np.random.uniform(10.0, 1000.0, rows).round(2),
    "Quantity": np.random.randint(1, 20, rows),
    "CustomerRating": np.random.choice([1, 2, 3, 4, 5, np.nan], rows, p=[0.05, 0.05, 0.1, 0.4, 0.3, 0.1]),
}

df = pd.DataFrame(data)

# Introduce some anomalies/data quality issues
df.loc[10, "Sales"] = 100000.0  # Outlier
df.loc[20, "Category"] = "Unknown"  # Inconsistency
df.loc[30:35, "Product"] = None  # Missing values

# Save to Excel
file_path = "test_sales_data.xlsx"
df.to_excel(file_path, index=False)
print(f"Created sample file: {os.path.abspath(file_path)}")
