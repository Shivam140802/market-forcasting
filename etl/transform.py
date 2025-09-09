import os
import numpy as np
import pandas as pd
from utils.logger import logger
from utils.exception import CustomException


class DataTransformer:
    def __init__(self, base_folder):
        try:
            self.base_folder = base_folder
            self.all_dfs = self.load_csv(base_folder)
            logger.info(f"Initialized DataTransformer with base folder: {base_folder}")
        except Exception as e:
            logger.error(f"Error initializing DataTransformer: {e}")
            raise CustomException("Failed to initialize DataTransformer", e)

    def load_csv(self, folder_path):
        all_dfs = []
        try:
            for company in os.listdir(folder_path):
                company_folder = os.path.join(folder_path, company)
                if not os.path.isdir(company_folder):
                    continue

                files = os.listdir(company_folder)
                if not files:
                    logger.warning(f"No files found in {company_folder}")
                    continue

                df_path = os.path.join(company_folder, files[0])
                logger.info(f"Processing file: {df_path}")

                df = pd.read_csv(df_path)

                if(len(df)<7000):
                    logger.warning(f"Dataframe in {df_path} has less than 7000 rows. Skipping.")
                    continue

                df = self.remove_header_rows(df)
                df = self.rename_columns(df)
                df = self.convert_numeric(df)
                df = self.handle_missing_values(df)
                df = self.add_columns(df, company)
                df = self.add_technical_indicators(df)
                df = self.remove_nan(df)

                all_dfs.append(df)

            logger.info(f"Loaded {len(all_dfs)} dataframes successfully.")
            return all_dfs

        except Exception as e:
            logger.error(f"Error loading CSVs from {folder_path}: {e}")
            raise CustomException("Error while loading CSVs", e)

    @staticmethod
    def remove_header_rows(df, n=2):
        return df.iloc[n:].reset_index(drop=True)

    @staticmethod
    def rename_columns(df):
        if "Price" in df.columns and "Date" not in df.columns:
            df = df.rename(columns={'Price': 'Date'})
        df['Date'] = pd.to_datetime(df['Date'], errors="coerce")
        df = df.sort_values('Date')
        return df.reset_index(drop=True)

    @staticmethod
    def handle_missing_values(df):
        df = df.ffill().bfill()
        return df.reset_index(drop=True)

    @staticmethod
    def add_columns(df, company):
        df['Company'] = company
        return df

    @staticmethod
    def convert_numeric(df):
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", ""), errors='coerce')
        return df
    
    @staticmethod
    def add_technical_indicators(df):
        close = df['Close']
        high = df['High']
        low = df['Low']
        volume = df['Volume']

        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        df['MACD'] = ema12 - ema26

        delta = close.diff()
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        roll_up = pd.Series(gain).ewm(span=14, adjust=False).mean()
        roll_down = pd.Series(loss).ewm(span=14, adjust=False).mean()
        rs = roll_up / roll_down
        df['RSI_14'] = 100 - (100 / (1 + rs))
        low14 = low.rolling(14).min()
        high14 = high.rolling(14).max()
        df['Stochastic_%K'] = 100 * (close - low14) / (high14 - low14)
        df['Stochastic_%D'] = df['Stochastic_%K'].rolling(3).mean()
        df['ROC'] = close.pct_change(periods=12) * 100

        high_low = high - low
        high_close = (high - close.shift()).abs()
        low_close = (low - close.shift()).abs()
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df['ATR'] = true_range.rolling(14).mean()

        obv = [0]
        for i in range(1, len(close)):
            if close[i] > close[i-1]:
                obv.append(obv[-1] + volume.iloc[i])
            elif close[i] < close[i-1]:
                obv.append(obv[-1] - volume.iloc[i])
            else:
                obv.append(obv[-1])
        df['OBV'] = obv    
        mfm = ((close - low) - (high - close)) / (high - low)  
        mfm = mfm.replace([np.inf, -np.inf], 0).fillna(0)
        mfv = mfm * volume
        df['ADL'] = mfv.cumsum()
        df['Chaikin_Oscillator'] = df['ADL'].ewm(span=3, adjust=False).mean() - df['ADL'].ewm(span=10, adjust=False).mean()
        vpt = ((close - close.shift(1)) / close.shift(1)) * volume
        df['VPT'] = vpt.cumsum()

        return df.reset_index(drop=True)

    @staticmethod
    def remove_nan(df):
        return df.dropna().reset_index(drop=True)

    def train_test_split(self, split='2020-01-01', save_folder="historical_data/structured"):
        try:
            train_dfs = []
            test_dfs = []

            for df in self.all_dfs:
                train, test= df[df['Date'] < split], df[df['Date'] >= split]
                train_dfs.append(train)
                test_dfs.append(test)

            train_df = pd.concat(train_dfs, ignore_index=True) if train_dfs else pd.DataFrame()
            test_df = pd.concat(test_dfs, ignore_index=True) if test_dfs else pd.DataFrame()

            os.makedirs(save_folder, exist_ok=True)

            # all the features combined
            try:
                combined_features = [
                    'Open', 'Close', 'High', 'Low', 'Volume', 'RSI_14', 'ATR', 'MACD',
                    'OBV', 'Chaikin_Oscillator', 'Company', 'Date'
                ]
                combined_train_df = train_df[combined_features]
                combined_test_df = test_df[combined_features]
                combined_train_df.to_csv(os.path.join(save_folder, "historical_train.csv"), index=False)
                combined_test_df.to_csv(os.path.join(save_folder, "historical_test.csv"), index=False)
                logger.info(f"Combined features saved at {save_folder}")
            except Exception as e:
                logger.error(f"Error saving combined features: {e}")
                raise CustomException("Failed to save combined features", e)

            return train_df, test_df

        except Exception as e:
            logger.error(f"Error during train-test split: {e}")
            raise CustomException("Failed during train-test split", e)

if __name__ == "__main__":
    base_folder = "/home/shivam-gupta/time-series/historical_data/unstructured"
    transformer = DataTransformer(base_folder)
    train_df, test_df = transformer.train_test_split()
    logger.info(f"Train Data Shape: {train_df.shape}")    