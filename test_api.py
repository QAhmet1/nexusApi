import requests

BASE_URL = "http://127.0.0.1:8000"

created_device_id =None
created_task_id =None


def test_get_all_devices():
    """
        EN: Check if the devices list is reachable.
        TR: Cihaz listesinin erişilebilir olup olmadığını kontrol eder.
        """
    response = requests.get(f"{BASE_URL}/devices")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_device_by_id():
    target_id = 1
    response = requests.get(f"{BASE_URL}/devices/{target_id}")

    # Hata mesajını daha detaylı görmek için:
    assert response.status_code == 200, f"API status code 404! message: {response.text}"

    data = response.json()
    print(f"data: {data}")
    assert data["id"] == target_id, f"Target ID {target_id}, response ID {data['id']}"
    assert data["brand"] == "Apple"

def test_get_device_with_invalid_type_id():
    response = requests.get(f"{BASE_URL}/devices/invalid-id")
    # FastAPI otomatik olarak 422 Unprocessable Entity dönmeli
    assert response.status_code == 422, f"API status code 400! message: {response.text}"
    assert "int" in response.text
    print("\nNegative Case: String ID handled correctly with 422.")

def test_devices_are_sorted_by_id():
    response = requests.get(f"{BASE_URL}/devices")
    assert response.status_code == 200
    devices = response.json()
    ids =[d["id"] for d in devices]
    assert ids == sorted(ids), f"Liste sirali degil! Gelen sira: {ids}"


def test_create_device_and_verify():
    global created_device_id
    device_data = {
        "brand": "Samsung",
        "model": "A32",
        "status": "In Use"
    }
    response = requests.post(f"{BASE_URL}/devices", json=device_data)
    assert response.status_code == 200
    data = response.json()
    created_device_id = data["device"]["id"]
    # assert data["success"] is True
    assert data["device"]["model"] == "A32"
    assert data["device"]["brand"] == "Samsung"
def test_create_device_with_missing_fields():
    incomplete_data = {}
    response = requests.post(f"{BASE_URL}/devices", json=incomplete_data)
    assert response.status_code == 422, f"API status code 422! message: {response.text}"
    print("Negative Case: Missing required fields rejected successfully.")

def test_update_device():
    # ID: 2 olan Samsung'un durumunu değiştirelim
    update_payload = {
        "id": 2,
        "brand": "Samsung",
        "model": "S23 Ultra",
        "status": "In Repair"
    }
    response = requests.put(f"{BASE_URL}/devices/2", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    print(f"data: {data}")
    assert data["success"] is True
    assert data["device"]["id"] == 2
    assert data["device"]["status"] == "In Repair"

def test_status_update_does_not_change_brand_and_model():
    target_id = 1
    update_payload = {
        "brand": "Samsung",
        "model": "S23 Ultra",
        "status": "unknown"
    }
    response = requests.patch(f"{BASE_URL}/devices/{target_id}", json=update_payload)
    data = response.json()
    assert response.status_code == 200
    assert data["device"]["id"] == target_id
    assert data["device"]["status"] == "unknown"
    assert data["device"]["brand"] == "Apple"
    assert data["device"]["model"] == "Iphone 14 Pro"


def test_create_task_and_assign_to_device():
    global created_task_id
    task_payload = {
    "tester_name": "Ahmet",
    "test_name": "API Performance Test",
    "status": "Pending"
    }
    response = requests.post(f"{BASE_URL}/tasks", json=task_payload)
    assert response.status_code == 200
    data = response.json()
    created_task_id = data["task"]["task_id"]
    assert data["task"]["test_name"] == "API Performance Test"
    assert data["task"]["status"] == "Pending"


def test_auto_assignment_logic():
    # EN: Send a task without device_id and see if API assigns one
    # TR: device_id olmadan bir task gönder ve API'nın atayıp atamadığını gör
    payload = {
        "tester_name": "Ahmet",
        "test_name": "Auto-Assign Test"
    }

    response = requests.post(f"{BASE_URL}/tasks", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["task"]["device_id"] is not None
    print(f"\nSmart Assignment: Task {data['task']['task_id']} auto-linked to Device {data['task']['device_id']}")

def test_delete_and_verify():
    target_id = created_device_id
    response = requests.delete(f"{BASE_URL}/devices/{target_id}")
    assert response.status_code == 200
    assert  "deleted successfully" in response.json()["message"]

    #verify that the device deleted
    verify_response = requests.get(f"{BASE_URL}/devices/{target_id}")
    assert verify_response.status_code == 404

def test_delete_and_verify_does_not_exist():
    target_id = created_device_id
    response = requests.delete(f"{BASE_URL}/devices/{target_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Device not found in DB"
    print(f"Negative Case: Deleting non-existent ID {created_device_id} handled correctly.")

def test_update_task_status():
    updated_payload = {
        "tester_name": "John",
        "test_name": "Login Test",
        "status": "In Use"
    }
    response = requests.put(f"{BASE_URL}/tasks/{created_task_id}", json=updated_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True

def test_delete_task():
    response = requests.delete(f"{BASE_URL}/tasks/{created_task_id}")
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]
    verify_response = requests.get(f"{BASE_URL}/tasks/{created_task_id}")
    assert verify_response.status_code == 404

def test_update_non_existent_task():
    payload = {
        "tester_name": "John",
        "test_name": "Login Test",
        "status": "In Use"
    }
    response = requests.put(f"{BASE_URL}/tasks/{created_task_id}", json=payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found in DB"

