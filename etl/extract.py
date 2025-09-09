import yfinance as yf
import os
import sys
import time
from utils.logger import logger
from utils.exception import CustomException


companies = {
  "AXP": "American Express Company",
  "BAC": "Bank of America Corporation",
  "C": "Citigroup Inc.",
  "WFC": "Wells Fargo & Company",
  "JPM": "JPMorgan Chase & Co.",
  "USB": "U.S. Bancorp",
  "PNC": "The PNC Financial Services Group, Inc.",
  "BK": "The Bank of New York Mellon Corporation",
  "STT": "State Street Corporation",
  "NTRS": "Northern Trust Corporation",
  "MTB": "M&T Bank Corporation",
  "RF": "Regions Financial Corporation",
  "FITB": "Fifth Third Bancorp",
  "HBAN": "Huntington Bancshares Incorporated",
  "KEY": "KeyCorp",
  "CMA": "Comerica Incorporated",
  "ZION": "Zions Bancorporation, N.A.",
  "SNV": "Synovus Financial Corp.",
  "FHN": "First Horizon Corporation",
  "FNB": "F.N.B. Corporation",
  "CBSH": "Commerce Bancshares, Inc.",
  "BOH": "Bank of Hawaii Corporation",
  "BOKF": "BOK Financial Corporation",
  "UMBF": "UMB Financial Corporation",
  "CBU": "Community Bank System, Inc.",
  "CFR": "Cullen/Frost Bankers, Inc.",
  "VLY": "Valley National Bancorp",
  "ONB": "Old National Bancorp",
  "TFC": "Truist Financial Corporation",
  "CFG": "Citizens Financial Group, Inc.",
  "COF": "Capital One Financial Corporation",
  "DFS": "Discover Financial Services",
  "BRK-B": "Berkshire Hathaway Inc.",
  "BLK": "BlackRock Inc.",
  "TROW": "T. Rowe Price Group, Inc.",
  "BEN": "Franklin Resources, Inc.",
  "RJF": "Raymond James Financial, Inc.",
  "SF": "Stifel Financial Corp.",
  "JEF": "Jefferies Financial Group Inc.",
  "SCHW": "The Charles Schwab Corporation",
  "ICE": "Intercontinental Exchange, Inc.",
  "CME": "CME Group Inc.",
  "NDAQ": "Nasdaq, Inc.",
  "CBOE": "Cboe Global Markets, Inc.",
  "SPGI": "S&P Global Inc.",
  "MCO": "Moody's Corporation",
  "AIG": "American International Group, Inc.",
  "AFL": "Aflac Incorporated",
  "HIG": "The Hartford Financial Services Group, Inc.",
  "LNC": "Lincoln National Corporation",
  "CINF": "Cincinnati Financial Corporation",
  "WRB": "W. R. Berkley Corporation",
  "CNA": "CNA Financial Corporation",
  "SIGI": "Selective Insurance Group, Inc.",
  "PFG": "Principal Financial Group, Inc.",
  "ALL": "The Allstate Corporation",
  "PRU": "Prudential Financial, Inc.",
  "MET": "MetLife Inc.",
  "TRV": "The Travelers Companies, Inc.",
  "PGR": "The Progressive Corporation",
  "BKU": "BankUnited, Inc.",
  "EWBC": "East West Bancorp, Inc.",
  "PB": "Prosperity Bancshares, Inc.",
  "FCF": "First Commonwealth Financial Corporation",
  "BPOP": "Popular, Inc."
}



folder = "historical_data/unstructure"
os.makedirs(folder, exist_ok=True)

for ticker, name in companies.items():
    
    safe_name = name.replace("/", "-").replace(":", "-")
    company_folder = os.path.join(folder, safe_name)
    os.makedirs(company_folder, exist_ok=True)
    
    try:
        data = yf.download(ticker, start="1985-01-01", end="2025-01-01", auto_adjust=True)
        file_path = os.path.join(company_folder, f"{ticker}.csv")
        data.to_csv(file_path)
        logger.info(f"Downloaded data for {ticker} and saved to {file_path}")
        time.sleep(3)
    except Exception as e:
        logger.error(f"Failed to download data for {ticker}: {e}")
        raise CustomException(e, sys)