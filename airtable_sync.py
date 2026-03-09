import os
import requests
import json

# Airtable Configuration
API_TOKEN = os.getenv("AIRTABLE_API_TOKEN")
BASE_ID_INTAKE = "apphq0re277bGViTc"
TABLE_ID_INTAKE = "tblaliijGTqnV3arD"
BASE_ID_MARKETING = "appTE2IzvAjkB39hL"  # Extracted from example URL in prompt
TABLE_ID_MARKETING = "tblk7JT6R5bKAIirI"

# Field IDs for Intake
FLD_FIRST_NAME = "fldM9q0TtvyYr05jj"
FLD_LAST_NAME = "fldO8wYKJ8KehkYU5"
FLD_APN = "flduwOn7AFoiQBpFh"
FLD_BUYING_STATUS = "fldIDftgkiMB57iUG"
FLD_DEAL_ID = "fldv3Mds8YukCV44U"

# Field IDs for Marketing
FLD_MKT_CODE = "fldbnGlxrplRAFDLo"
FLD_MKT_TASK_NAME = "fldiTeWgo514iCtEO"
FLD_MKT_STATUS = "fldlcX5HZyUur5qkh"
FLD_MKT_LINKED_DEAL = "fldvW98yGqZsP0k9w"

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

def get_latest_intake_record():
    """Fetches the latest record from Acquisition Intake sorted by createdTime descending."""
    url = f"https://api.airtable.com/v0/{BASE_ID_INTAKE}/{TABLE_ID_INTAKE}"
    params = {
        "maxRecords": 1,
        "sort[0][field]": "Created",
        "sort[0][direction]": "desc"
    }
    response = requests.get(url, headers=HEADERS, params=params)
    response.raise_for_status()
    records = response.json().get("records", [])
    return records[0] if records else None

def record_exists_in_marketing(deal_id):
    """Checks if a record with the given Deal ID already exists in Marketing Tasks."""
    url = f"https://api.airtable.com/v0/{BASE_ID_MARKETING}/{TABLE_ID_MARKETING}"
    # Filter by Linked Deal field matching the deal_id
    params = {
        "filterByFormula": f"{{Linked Deal}} = '{deal_id}'",
        "maxRecords": 1
    }
    response = requests.get(url, headers=HEADERS, params=params)
    response.raise_for_status()
    return len(response.json().get("records", [])) > 0

def create_marketing_record(fields_data):
    """Creates a new record in the Marketing Tasks table."""
    url = f"https://api.airtable.com/v0/{BASE_ID_MARKETING}/{TABLE_ID_MARKETING}"
    data = {
        "records": [
            {
                "fields": fields_data
            }
        ]
    }
    response = requests.post(url, headers=HEADERS, json=data)
    response.raise_for_status()
    print("Successfully created marketing record.")

def main():
    if not API_TOKEN:
        print("Error: AIRTABLE_API_TOKEN environment variable not set.")
        return

    print("Fetching latest intake record...")
    record = get_latest_intake_record()
    
    if not record:
        print("No records found in Acquisition Intake.")
        return

    fields = record.get("fields", {})
    status = fields.get("If Yes, Set Buying Status")
    deal_id = fields.get("Deal ID")
    
    print(f"Latest Record ID: {record.get('id')}, Status: {status}, Deal ID: {deal_id}")

    if status == "Purchase Complete":
        if deal_id and record_exists_in_marketing(deal_id):
            print(f"Record for Deal ID {deal_id} already exists in Marketing Tasks. Skipping.")
            return

        # Prepare code: {Initial of First Name}{Last Name}{APN}
        first_name = fields.get("Seller First Name", "")
        last_name = fields.get("Seller Last Name", "")
        apn = fields.get("APN", "")
        
        initial = first_name[0].upper() if first_name else ""
        clean_last_name = last_name.strip()
        code = f"{initial}{clean_last_name}{apn}"

        marketing_fields = {
            "Code": code,
            "Task Name": "Marketing Setup",
            "Status": "Todo",
            "Linked Deal": deal_id
        }
        
        print(f"Creating marketing record with code: {code}")
        create_marketing_record(marketing_fields)
    else:
        print("Status is not 'Purchase Complete'. Nothing to do.")

if __name__ == "__main__":
    main()
