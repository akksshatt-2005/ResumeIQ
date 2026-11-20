
import pandas as pd

# Load our resume dataset
df = pd.read_csv("data/sample_resumes.csv")

# Display the dataset
print(df)

# Display total number of resumes
print("\nTotal resumes:", len(df))

# Display available categories
print("\nResume categories:")
print(df["category"].unique())
