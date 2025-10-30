import os
import requests
import json
import streamlit as st
from dotenv import load_dotenv

load_dotenv()  

def get_backend_response(date, store_id, order_no, phone_number):
    base_url = os.getenv("BACKEND_URL")
    functions_key = os.getenv("FUNCTIONS_KEY")

    params = {
        "date": date,
        "Store": store_id,
        "OrderNum": order_no
    }
    headers = {
        "x-functions-key": functions_key
    }
    response = requests.get(base_url, params=params, headers=headers)
    response.raise_for_status()
    return response.json()

def authenticate_orchestrator():
    auth_url = "https://cloud.uipath.com/identity_/connect/token"  # Your working Postman token URL
    client_id = os.getenv("UIPATH_CLIENT_ID")
    client_secret = os.getenv("UIPATH_CLIENT_SECRET")
    tenant_name = os.getenv("UIPATH_TENANT_NAME")
    org_name = os.getenv("UIPATH_ORG_NAME")

    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": "OR.Queues"  
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    resp = requests.post(auth_url, data=data, headers=headers)
    if resp.status_code != 200:
        print("Authentication failed:", resp.text)
    resp.raise_for_status()
    return resp.json()["access_token"]

def add_queue_item_to_orchestrator(payload):
    token = authenticate_orchestrator()
    orchestrator_url = os.getenv("UIPATH_ORCHESTRATOR_URL")
    tenant_name = os.getenv("UIPATH_TENANT_NAME")
    folder_id = os.getenv("UIPATH_FOLDER_ID")
    queue_name = os.getenv("UIPATH_QUEUE_NAME")

    url = f"{orchestrator_url}/odata/Queues/UiPathODataSvc.AddQueueItem"
    item_payload = {
        "itemData": {
            "Name": queue_name,
            "Priority": "Normal",
            "SpecificContent": payload
        }
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "X-UIPATH-TenantName": tenant_name,  # Must match Postman
        "X-UIPATH-OrganizationUnitId": folder_id
    }
    response = requests.post(url, json=item_payload, headers=headers)
    response.raise_for_status()
    return response.json()
import json
import streamlit as st

def process_and_enqueue(refund_data, parsed, phone_number, selected_item_names,loyalty_number=""):
    order_no = parsed.get("order_no") or st.session_state.get("invoice_order_no", "")
    store_id = parsed.get("store_id") or st.session_state.get("invoice_store_id", "")
    date = parsed.get("date") or st.session_state.get("invoice_date", "")

    all_items = (
        parsed.get("Items") or
        parsed.get("selected_items") or
        st.session_state.get("parsed_selected_items", [])
    )
    if not isinstance(all_items, list):
        all_items = []  

    filtered_items = []
    seen = set()
    for name in selected_item_names:
        for item in all_items:
            if item.get("Description") == name and name not in seen:
                filtered_items.append(item)
                seen.add(name)
                break  
    date_str = date.replace("-", "")[-6:]  
    reference = f"{order_no}_{store_id}_{date_str}"        
    file_content = {
        "PhoneNumber": phone_number,
        "OrderNum": order_no,
        "Store": store_id,
        "Date": date,
        "CardNumber": loyalty_number,
        "Language": parsed.get("language", "0"),
        "IssueType": parsed.get("issue_type", "missing"),
        "SelectedItems": filtered_items  # This will be a list of objects
    }

    payload = {
        "Specific Data": "Object",  # Key as per your requirement
        "FileContent": json.dumps(file_content)  # JSON string for entire payload
    }

    print(f"[Specific Data: Object]()")
    print(f"[FileContent: {json.dumps(file_content)} ]()")

    add_queue_item_to_orchestrator(payload)

# def process_and_enqueue(refund_data, parsed, phone_number, selected_item_names):
#     order_no = parsed.get("order_no") or st.session_state.get("invoice_order_no", "")
#     store_id = parsed.get("store_id") or st.session_state.get("invoice_store_id", "")
#     date = parsed.get("date") or st.session_state.get("invoice_date", "")
#     all_items = parsed.get("selected_items") or st.session_state.get("parsed_selected_items", [])

#     # # Filter only the selected items by 'Description' matching
#     # filtered_items = [
#     #     item for item in all_items
#     #     if item.get("Description") in selected_item_names
#     # ]
#     if not isinstance(all_items, list):
#     all_items = []  # Fallback for safety

# filtered_items = []
# seen = set()
# for name in selected_item_names:
#     for item in all_items:
#         if item.get("Description") == name and name not in seen:
#             filtered_items.append(item)
#             seen.add(name)
#             break  # Only take the first matching




#     file_content = {
#         "PhoneNumber": phone_number,
#         "OrderNum": order_no,
#         "Store": store_id,
#         "Date": date,
#         "CardNumber": parsed.get("card_number", ""),
#         "Language": parsed.get("language", "0"),
#         "IssueType": parsed.get("issue_type", "missing"),
#         "SelectedItems": filtered_items  # Keep as list of objects here, NOT a JSON string
#     }

#     # Prepare payload by JSON dumping file_content as a single JSON string value mapped to "FileContent"
#     payload = {
#         "Specific Data": "Object",  # Added as per your output format example
#         "FileContent": json.dumps(file_content)
#     }

#     # Debug print to confirm format you want
#     print(f"[Specific Data: Object]()")
#     print(f"[FileContent: {json.dumps(file_content)} ]()")

#     # Send to orchestrator queue with this correctly formatted payload
#     add_queue_item_to_orchestrator(payload)
