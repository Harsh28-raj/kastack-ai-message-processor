import os
import json
import pandas as pd
from nlp_engine import LocalNLPEngine

def main():
    dataset_path = 'data/dataset.csv'
    output_dir = 'outputs'
    os.makedirs(output_dir, exist_ok=True)

    if not os.path.exists(dataset_path):
        print(f"Error: {dataset_path} not found. Please place dataset.csv inside 'data/' folder.")
        return

    df = pd.read_csv(dataset_path)
    # Rule: Ensure chronological ordering by Timestamp
    if 'Timestamp' in df.columns:
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df = df.sort_values(by='Timestamp')

    engine = LocalNLPEngine()

    classification_results = []
    extracted_items = []
    sensitive_detections = []

    item_counter = 1

    for _, row in df.iterrows():
        msg_id = str(row['Message ID'])
        sender = str(row.get('Sender', ''))
        msg_text = str(row['Message'])

        # 1. Classification & Sensitivity Detection
        class_res = engine.classify_message(msg_text, msg_id)
        classification_results.append(class_res)

        # 2. Sensitivity Details Logging
        res = engine.detect_and_mask_sensitivity(msg_text, msg_id)
        if res["is_sensitive"]:
            sensitive_detections.append(res["details"])

        # 3. Task & Event Extraction
        extracted_item = engine.extract_task_or_event(msg_id, msg_text, sender, class_res['category'], item_counter)
        if extracted_item:
            extracted_items.append(extracted_item)
            item_counter += 1

    # Save output files
    with open(os.path.join(output_dir, 'classification_results.json'), 'w') as f:
        json.dump(classification_results, f, indent=2)

    with open(os.path.join(output_dir, 'tasks_and_events.json'), 'w') as f:
        json.dump(extracted_items, f, indent=2)

    with open(os.path.join(output_dir, 'sensitive_information.json'), 'w') as f:
        json.dump(sensitive_detections, f, indent=2)

    print(f"✅ Successfully processed {len(df)} messages.")
    print(f"📁 Output JSON files generated in '{output_dir}/'.")

if __name__ == '__main__':
    main()
