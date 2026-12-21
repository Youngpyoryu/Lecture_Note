import pandas as pd
df = pd.read_csv("orders.csv")
df1 = pd.read_csv("employess.csv")

result = pd.concat([df,df1])
print(result)
# 열 방향으로
result = pd.concat([df,df1], axis=1)
# Merge를 하려면 innter join(교집합), outer join(합집합) 이 되어야 함
# CROSS JOIN : 연결 조건 없이 양쪽 데이터의 모든 조합을 만드는 것.
result = pd.merge(df,df1, how="cross")