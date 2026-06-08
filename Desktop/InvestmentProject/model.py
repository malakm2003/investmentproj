# week4_model.py
import pandas as pd
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error
import numpy as np
import joblib
from datetime import datetime

# --------------------------
# 1️⃣ Connect to PostgreSQL
# --------------------------
DB_URL = "postgresql://malak.abdelhamid@localhost:5432/real_estate"  # update with your credentials
engine = create_engine(DB_URL)

# Load cleaned data
query = "SELECT * FROM cleaned_properties;"  # use your actual table name
df = pd.read_sql(query, engine)

# --------------------------
# 2️⃣ Data Preparation
# --------------------------
# Keep only relevant numeric columns
df = df[['price', 'size', 'rooms', 'latitude', 'longitude']].copy()

# Clean and convert price (remove "EGP", commas, and extract numbers)
df['price'] = df['price'].astype(str).str.replace('EGP', '', case=False, regex=False)
df['price'] = df['price'].str.replace(',', '', regex=False)
df['price'] = pd.to_numeric(df['price'], errors='coerce')

# Clean and convert size (remove "sqm" and extract numbers)
df['size'] = df['size'].astype(str).str.replace('sqm', '', case=False, regex=False)
df['size'] = pd.to_numeric(df['size'], errors='coerce')

# Clean and convert rooms (remove "rooms" and extract numbers)
df['rooms'] = df['rooms'].astype(str).str.replace('rooms', '', case=False, regex=False)
df['rooms'] = pd.to_numeric(df['rooms'], errors='coerce')

# Convert latitude and longitude to numeric
df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')

# Drop rows with missing values
df.dropna(inplace=True)

print(f"📊 Loaded {len(df)} properties with complete data")

# --------------------------
# 3️⃣ Train/Test Split
# --------------------------
X = df[['size', 'rooms', 'latitude', 'longitude']]
y = df['price']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# --------------------------
# 4️⃣ Train Model
# --------------------------
model = LinearRegression()
model.fit(X_train, y_train)

# --------------------------
# 5️⃣ Evaluate Model
# --------------------------
y_pred = model.predict(X_test)
r2 = r2_score(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)

print(f"✅ Model trained successfully!")
print(f"R² Score: {r2:.3f}")
print(f"Mean Absolute Error: {mae:,.0f} EGP")

# --------------------------
# 5️⃣ Save Model
# --------------------------
model_filename = 'property_price_model.joblib'
joblib.dump(model, model_filename)
print(f"💾 Model saved to '{model_filename}'")

# --------------------------
# 6️⃣ Predict for All Listings
# --------------------------
df['predicted_price'] = model.predict(X)
df['price_diff'] = df['price'] - df['predicted_price']

# Tag each listing
def tag_listing(row):
    if row['price_diff'] < -0.1 * row['predicted_price']:
        return 'Underpriced'
    elif row['price_diff'] > 0.1 * row['predicted_price']:
        return 'Overpriced'
    else:
        return 'Fair'

df['tag'] = df.apply(tag_listing, axis=1)

# --------------------------
# 7️⃣ Save Results Back to DB
# --------------------------
df.to_sql('properties_with_predictions', engine, if_exists='replace', index=False)
print("📊 Predictions and tags saved to 'properties_with_predictions' table.")

# --------------------------
# 8️⃣ Export Results to CSV
# --------------------------
csv_filename = f'property_predictions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
df.to_csv(csv_filename, index=False)
print(f"📄 Results exported to '{csv_filename}'")

# Also save a "latest" version for easy access
df.to_csv('property_predictions_latest.csv', index=False)
print(f"📄 Latest results also saved to 'property_predictions_latest.csv'")

# --------------------------
# 9️⃣ (Optional) Print Summary
# --------------------------
summary = df['tag'].value_counts()
print("\nTag Summary:")
print(summary)

# --------------------------
# 🔟 (Optional) Plot Results
# --------------------------
try:
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    import matplotlib.pyplot as plt
    plt.figure(figsize=(10, 6))
    plt.scatter(df['predicted_price'], df['price'], alpha=0.5)
    plt.xlabel('Predicted Price (EGP)')
    plt.ylabel('Actual Price (EGP)')
    plt.title('Predicted vs Actual Property Prices')
    plt.plot([df['price'].min(), df['price'].max()], [df['price'].min(), df['price'].max()], 'r--', lw=2, label='Perfect Prediction')
    plt.legend()
    plt.tight_layout()
    plt.savefig('price_predictions.png', dpi=150)
    print("📈 Plot saved to 'price_predictions.png'")
    plt.close()
except Exception as e:
    print("Plot skipped:", e)
