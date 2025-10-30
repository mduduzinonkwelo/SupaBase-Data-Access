import pandas as pd
from supabase import create_client, Client

# Supabase credentials
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InhzaXBpcWxnbGRjdGxxdWpsZWZvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjEyNzIxNzUsImV4cCI6MjA3Njg0ODE3NX0.qttQrSztHxKg2rxFZHPreimQHMJ6E8HALFfNkv_kQ38"
url = "https://xsipiqlgldctlqujlefo.supabase.co"
supabase: Client = create_client(url, key)

# 1️⃣ Load tables from Supabase
df_transactions = pd.DataFrame(
    supabase.table("fact_transactions").select("*").execute().data
)
df_accounts = pd.DataFrame(
    supabase.table("dim_accounts").select("*").execute().data
)
df_users = pd.DataFrame(
    supabase.table("dim_users").select("*").execute().data
)
df_merchants = pd.DataFrame(
    supabase.table("dim_merchants").select("*").execute().data
)

# 2️⃣ Rename conflicting columns to avoid pandas merge errors
df_transactions = df_transactions.rename(columns={
    'created_at': 'transaction_created_at',
    'updated_at': 'transaction_updated_at'
})
df_accounts = df_accounts.rename(columns={
    'created_at': 'account_created_at',
    'last_activity': 'account_last_activity'
})
df_users = df_users.rename(columns={
    'created_at': 'user_created_at',
    'updated_at': 'user_updated_at'
})
df_merchants = df_merchants.rename(columns={
    'created_at': 'merchant_created_at'
})

# 3️⃣ Merge tables step by step
# Merge transactions with accounts
df_merged = pd.merge(
    df_transactions, df_accounts, on="account_id", how="left"
)

# Merge with users
df_merged = pd.merge(
    df_merged, df_users, on="user_id", how="left"
)

# Merge with merchants (use suffixes to prevent conflicts if needed)
df_merged = pd.merge(
    df_merged, df_merchants, on="merchant_id", how="left"
)

# 4️⃣ Quick look at the merged DataFrame
print("Merged DataFrame shape:", df_merged.shape)
print(df_merged.head())

print(len(df_merged))

print(df_merged["user_id"].isna().sum())
print(df_merged["address"].isna().sum())
print(df_merged["user_updated_at"].isna().sum())
print(df_merged["merchant_city"].isna().sum())
print(df_merged["merchant_country"].isna().sum())
# ✅ Now df_merged is ready for cleaning, feature engineering, standardization, and modeling
