import  json
import os


DB_FILE = "data.json"
#Load data fro json
def load_db():
    if not os.path.exists(DB_FILE):
        initial_data = {
            "devices":[
                {"id": 1,"brand": "Apple","model": "Iphone 14 Pro","status": "Available"
                },
                { "id": 2,"brand": "Samsung","model": "S23","status": "Available"}
            ],
            "tasks":[]
        }
        save_db(initial_data)
        return initial_data
    with open(DB_FILE, "r") as f:
        return json.load(f)
def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

