"""To read the input data files under /data folder using Pandas library, clean and prepare them into JSONL
format required for finetuning"""

import pandas as pd
import json
import os

# Function to prepare JSONL from CSV
def prepare_jsonl(input_file, output_file, querycolumn, responsecolumn):
    df = pd.read_csv(input_file)
    df = df.dropna()
    with open(output_file, 'a') as f:
        for _, row in df.iterrows():
            json.dump({
                "messages": [
                    {"role": "system", "content": "You are a helpful banking assistant."},
                    {"role": "user", "content": row[querycolumn]},
                    {"role": "assistant", "content": row[responsecolumn]}
                ]
            }, f)
            f.write('\n')

    print(f"Prepared {output_file} with {len(df)} records.")
if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    input_file1 = os.path.join(data_dir, 'faq.csv')
    input_file2 = os.path.join(data_dir, 'transcripts.csv')
    output_file = os.path.join(data_dir, 'training_data.jsonl')
    prepare_jsonl(input_file1, output_file, 'question', 'answer')
    prepare_jsonl(input_file2, output_file, 'customer_message', 'agent_response')