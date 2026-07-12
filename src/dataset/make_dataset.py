import pandas as pd
from pathlib import Path


def excel_to_csv(input_path: Path, output_path: Path):
    df = pd.read_excel(input_path)
    df.to_csv(output_path, index=False)
    return output_path


def load_processed(path: Path):
    return pd.read_csv(path)
