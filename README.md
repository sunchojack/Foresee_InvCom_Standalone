# Purpose:

This repository builds upon the investpy package to download and process historical
Investing.com economic calendar data. 

# Workflow:

1. Set date range in config.py.

2. Use the iterative data getter for daily investing.com data. You get both
daily csvs and a combined csv. The combined csv is saved with a timestamp in the filename.

3. In the transpose.py, set the input filename to the raw combined csv from above;
run the script. It will output two datasets:

### Long-format cleaned csv,
which is just a contatenation of daily csvs with dates converted to datetime format. 
It is more convenient should the user wish to process the data themselves.
 
### Transposed forward-filled wide-format cleaned csv, with

  - dates as rows
  - economic events as columns
  - numeric actual values, converted from strings per Inv.com (50B -> 50000000000)
  - extracted month information from event names (e.g., "(Jan)") and adjust dates accordingly for quarterly events.
  - month patterns removed from event names
  - forward-filled missing values within each event column (see code
  - removal of quarterly data columns (Q1, Q2, etc)
  - linear interpolation to fill remaining missing values

The final blueprint for the data is the idea of Mahdi Ghodsi. This format
should be more suitable for LSTM and transformer-based models (other repos).
