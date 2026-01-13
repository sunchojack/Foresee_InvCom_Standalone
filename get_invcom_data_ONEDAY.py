import pandas as pd
import investpy as inv
import datetime

help(inv)
x = inv.news.economic_calendar()

print(x)
today = datetime.date.today()
x.to_csv(f'{today}_econcalendar_investingcom.csv', index=False)