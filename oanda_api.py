import pandas as pd
import numpy as np
import re
import time
#from oandapyV20.endpoints.transactions import TransactionIDRange
from oandapyV20 import API
import oandapyV20.endpoints.transactions as transactions
#import oandapyV20.endpoints.accounts as accounts

#https://api-fxtrade.oanda.com
# --- Configuration ---
ACCESS_TOKEN = ""
ACCOUNT_ID = ""
ENVIRONMENT = "live"                  # or "practice"
# --- API setup ---
client = API(access_token=ACCESS_TOKEN, environment=ENVIRONMENT)

def loop_trx(start_id, end_id, chunk_size=1000, sleep_sec=1):
    all_trx = []
    
    for from_id in range(start_id, end_id + 1, chunk_size):
        to_id = min(from_id + chunk_size - 1, end_id)
        params = {"from": str(from_id), "to": str(to_id)}
        
        r = transactions.TransactionIDRange(accountID=ACCOUNT_ID, params=params)
        client.request(r)
        
        all_trx.extend(r.response.get("transactions", []))
        #print(f"Fetched {len(r.response.get('transactions', []))} transactions from {from_id} to {to_id}")
        
        time.sleep(sleep_sec)  # avoid rate limits
    
    return pd.DataFrame(all_trx)

raw_data = loop_trx(1, 4387)
#raw_data.to_pickle('range_1_4387.pickle')
# -----------------------------------------------------------------------------
df= raw_data.copy(deep=True)
# Convert
df['time'] = pd.to_datetime(df['time'])
df['accountBalance'] = df['accountBalance'].astype(float)
df['amount'] = df['amount'].astype(float)
df['id'] = df['id'].astype(int)
df['financing'] = df['financing'].astype(float)
df['pl'] = df['pl'].astype(float)
#df['amount_ffill'] = df['amount'].ffill()
#df['accountBalance_ffill'] = df['accountBalance'].ffill()

def avoid_timezone():
    for col in df.select_dtypes(include=['datetimetz']).columns:
        df[col] = df[col].dt.tz_localize(None)
    return df
#avoid_timezone().to_excel('df.xlsx')

# CHART
# Account balance over time
df[['time', 'accountBalance']].set_index('time').dropna().plot()
(df['accountBalance']- df['amount_ffill'].abs()).dropna().plot()
(df['accountBalance_ffill']- df['amount_ffill']).dropna().plot()
# Transfers
df[df['type']=='TRANSFER_FUNDS'][['time', 'amount']].set_index('time').dropna().plot()
# Financing
df[['time', 'financing']].set_index('time').dropna().plot()
df['financing'].cumsum().dropna().plot()
# PL
df[['time', 'pl']].set_index('time').plot()
df['pl'].cumsum().dropna().plot()

df[['time','financing', 'pl']].set_index('time').cumsum().dropna().plot()
df[['time','financing', 'pl']].set_index('time').sum(axis=1).cumsum().dropna().plot()

df.groupby('type')['id'].count()
df['amount'].value_counts()
