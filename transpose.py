import pandas as pd
import calendar
from datetime import datetime
import re


input_filename = '2025-09-01 00:00:00_2025-09-30 00:00:00_econcalendar_full.csv'

ZONE = 'united states'
intermediate_filename = f"invcom_{ZONE.replace(" ", "_")}_econcalendar_simple.csv"
output_filename = f"invcom_{ZONE.replace(" ", "_")}_econcalendar_transposed_wide.csv"

# parser function for normalizing text values to figures
def parse_actual(value):
    if pd.isna(value) or str(value).strip().lower() in ['na', '', 'nan', '[SPEECH]']:
        return None

    value = str(value).strip().upper().replace(',', '')

    # if isinstance(value, (int, float)):
    #     return float(value)

    if value.endswith('%'):
        try:
            return float(value.replace('%', '')) / 100
        except ValueError:
            raise ValueError(f"Invalid percentage format: {value}")

    if value.endswith('T'):
        try:
            return float(value.replace('T', '')) * 1_000_000_000_000
        except ValueError:
            raise ValueError(f"Invalid number format with T suffix: {value}")
    elif value.endswith('B'):
        try:
            return float(value.replace('B', '')) * 1_000_000_000
        except ValueError:
            raise ValueError(f"Invalid number format with B suffix: {value}")
    elif value.endswith('M'):
        try:
            return float(value.replace('M', '')) * 1_000_000
        except ValueError:
            raise ValueError(f"Invalid number format with M suffix: {value}")
    elif value.endswith('K'):
        try:
            return float(value.replace('K', '')) * 1_000
        except ValueError:
            raise ValueError(f"Invalid number format with K suffix: {value}")

    try:
        return float(value)
    except ValueError:
        raise ValueError(f"Unparseable value: {value}")


df_all = pd.read_csv(input_filename)


# countries_present = df_all['zone'].unique()
# print(countries_present)

df = df_all[df_all['zone'] == ZONE].copy()
# df = df_all[df_all['currency'] == 'SAR']
df['date'] = pd.to_datetime(df['date'], dayfirst=True)
# df = df[df['date'] <= pd.to_datetime(datetime.now().strftime('%d-%m-%Y'))]

df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month
df['day'] = df['date'].dt.day
df.sort_values('date', inplace=True)

df.to_csv(f'dataout/{intermediate_filename}', index=False)

df.dropna(subset=['actual'], inplace=True)
df['actual_numeric'] = df['actual'].apply(parse_actual)

print("Summary statistics of actual_numeric:")
print(df['actual_numeric'].describe())
print("Number of zero values in actual_numeric:", (df['actual_numeric'] == 0.0).sum())

print(df.loc[df['actual_numeric'] == 0, ('event', 'actual', 'actual_numeric')])


months_dict = {
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
}

month_pattern = r'\(\s*(' + '|'.join(months_dict) + r')\s*\)'

month_map = {m: i for i, m in enumerate(calendar.month_abbr) if m}

df['event'] = df['event'].astype(str)
df['event_month'] = df['event'].str.extract(r'\(\s*(' + '|'.join(months_dict) + r')\s*\)')[0]
df['event_month_num'] = df['event_month'].map(month_map)

df['adjusted_date'] = df.apply(
    lambda row: row['date'].replace(
        year=row['date'].year - 1 if row['event_month_num'] > row['date'].month else row['date'].year,
        month=int(row['event_month_num']),
        day=min(row['day'], 28)  # Ensure day is valid (handling months with less than 31 days)
    ) if not pd.isna(row['event_month_num']) else row['date'],
    axis=1
)


df['adjusted_date'] = pd.to_datetime(df['adjusted_date'], format = '%Y-%m-%d')
df['date'] = df['adjusted_date']

df['year'] = df['adjusted_date'].dt.year
df['month'] = df['adjusted_date'].dt.month

df['event'] = df['event'].astype(str).replace(month_pattern, '', regex=True).str.strip()


df_pivot = df.pivot_table(index=['year', 'month'], columns='event', values='actual_numeric', aggfunc='last').reset_index()

cols = df_pivot.columns.difference(['year', 'month'])

# mask for non-final NaNs
not_last_na = df_pivot[cols].iloc[::-1].ffill()[::-1].notna()

df_pivot[cols] = df_pivot[cols].where(not_last_na, df_pivot[cols].ffill())

q_pattern = re.compile(r'(.+)\s+\(Q[1-4]\)$')
qoq_pattern = re.compile(r'(.+)\s+\(QoQ\)$')
quarter_cols = [c for c in df_pivot.columns if q_pattern.match(c) or qoq_pattern.match(c)]
print(quarter_cols)

quarter_months = {
    'Q1': [1, 2, 3],
    'Q2': [4, 5, 6],
    'Q3': [7, 8, 9],
    'Q4': [10, 11, 12],
}

df_pivot.drop(columns=quarter_cols, inplace=True)
df_out = df_pivot.interpolate(method='linear')


try:
    df_out.to_csv(f"dataout/{output_filename}", index=False)
    print(f"Successfully saved output to dataout/{output_filename}.csv")
except Exception as e:
    print(f"Error saving output file: {e}")