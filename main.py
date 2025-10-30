from supabase import create_client, Client
import pandas as pd

key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InhzaXBpcWxnbGRjdGxxdWpsZWZvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjEyNzIxNzUsImV4cCI6MjA3Njg0ODE3NX0.qttQrSztHxKg2rxFZHPreimQHMJ6E8HALFfNkv_kQ38"
url = "https://xsipiqlgldctlqujlefo.supabase.co"

supabase: Client = create_client(url, key)

fact_trans = supabase.table("fact_transactions").select("*").execute()
users = supabase.table("dim_users").select("*").execute()
accounts = supabase.table("dim_accounts").select("*").execute()
merchants = supabase.table("dim_merchants").select("*").execute()
devices = supabase.table("dim_devices").select("*").execute()
locations = supabase.table("dim_locations").select("*").execute()
beneficiaries = supabase.table("dim_beneficiaries").select("*").execute()
transaction_types = supabase.table("dim_transaction_types").select("*").execute()
fact_payments = supabase.table("fact_payments").select("*").execute()


# Convert to DataFrame
df_fact_trans = pd.DataFrame(fact_trans.data)
df_users = pd.DataFrame(users.data)
df_accounts = pd.DataFrame(accounts.data)
df_merchants = pd.DataFrame(merchants.data)
df_devices = pd.DataFrame(devices.data)
df_locations = pd.DataFrame(locations.data)
df_beneficiaries = pd.DataFrame(beneficiaries.data)
df_transaction_types = pd.DataFrame(transaction_types.data)
df_fact_payments = pd.DataFrame(fact_payments.data)


# Quick look
print(df_fact_trans.head())
print(df_users.head())
print(df_accounts.head())
print(df_merchants.head())
print(df_devices.head())
print(df_locations.head())
print(df_beneficiaries.head())
print(df_transaction_types.head())
print(df_fact_payments.head())


#tables = supabase.rpc("pg_tables").execute()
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

# 5️⃣ Optional: list which table each column came from
table_mapping = {}
for col in df_merged.columns:
    if col in df_transactions.columns:
        table_mapping[col] = 'fact_transactions'
    elif col in df_accounts.columns:
        table_mapping[col] = 'dim_accounts'
    elif col in df_users.columns:
        table_mapping[col] = 'dim_users'
    elif col in df_merchants.columns:
        table_mapping[col] = 'dim_merchants'
print("Column origins:\n", table_mapping)

# ✅ Now df_merged is ready for cleaning, feature engineering, standardizati