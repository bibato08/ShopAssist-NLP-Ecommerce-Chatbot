import pandas as pd

file_path = "data/products.csv"

df = pd.read_csv(file_path)

print("=" * 60)
print("SHOPASSIST PRODUCT DATASET")
print("=" * 60)

print("\nDataset shape:")
print(df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nFirst 5 products:")
print(df.head())

print("\nMissing values:")
print(df.isnull().sum())

print("\nProduct categories:")
print(df["category"].value_counts())

print("\nBrands:")
print(df["brand"].value_counts())

print("\nPrice statistics:")
print(df["price"].describe())

print("\nRating statistics:")
print(df["rating"].describe())