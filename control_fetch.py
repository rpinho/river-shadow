from fetch import *
sites=pd.read_csv('sites.csv').merge(pd.read_csv('coverage.csv').query('main'),left_on=['day','site'],right_on=['event','site'])
jobs=[(str((pd.Timestamp(day)+pd.DateOffset(years=1)).date()),j,list(df.site[j:j+3])) for day,df in sites.groupby('day') for j in range(0,len(df),3)]
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(fetch,jobs))
