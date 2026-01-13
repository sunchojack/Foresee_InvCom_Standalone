from config import START_DATE, END_DATE
import investpy as inv
import pandas as pd
import datetime


start = datetime.datetime.strptime(START_DATE, "%d/%m/%Y")
end   = datetime.datetime.strptime(END_DATE, "%d/%m/%Y")

dfs = []

current = start
while current <= end:
    from_d = current.strftime("%d/%m/%Y")
    to_d   = (current + datetime.timedelta(days=1)).strftime("%d/%m/%Y")
    try:
        df = inv.news.economic_calendar(from_date=from_d, to_date=to_d)
        dfs.append(df)
        # save daily CSV
        df.to_csv(f"daily_csv/{current.strftime('%Y-%m-%d')}_econcalendar.csv", index=False)
    except Exception:
        pass
    current += datetime.timedelta(days=1)

# concatenate all into a single CSV
out = pd.concat(dfs, ignore_index=True)
out.to_csv(f"{start}_{end}_econcalendar_full.csv", index=False)
