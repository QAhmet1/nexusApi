from fastapi import FastAPI, HTTPException
from models import TestTask, Device
from services import DeviceService, TaskService
from database import load_db, save_db
import uvicorn

load_db()

app = FastAPI(title="NexusDevice-API")


@app.get("/")
def home():
    return {"message:": " Welcome to NexusDevice-API Portfolio Project"}


"""
    EN: Add a new device to the database.
    TR: Veritabanına yeni bir cihaz ekler.
    """


@app.post("/devices")
def create_device(device: Device):
    try:
        db = load_db()
        # 1. Mevcut cihazlar listesini kontrol et
        devices = db.get("devices", [])

        # 2. Otomatik ID Atama (Daha sağlam mantık)
        if devices:
            # Sadece int olan ID'leri filtreleyerek max alalım (Hata payını sıfırlar)
            existing_ids = [d["id"] for d in devices if isinstance(d.get("id"), int)]
            new_id = max(existing_ids) + 1 if existing_ids else 1
        else:
            new_id = 1

        # 3. Veriyi sözlüğe çevir ve ID'yi bas
        # Pydantic v2 için model_dump(), v1 için dict() kullanmalısın
        device_data = device.model_dump() if hasattr(device, 'model_dump') else device.dict()
        device_data["id"] = new_id

        # 4. Kaydet
        db["devices"].append(device_data)
        save_db(db)

        return {"message": "Success", "device": device_data}

    except Exception as e:
    # 500 hatasının asıl sebebini terminalde görmek için:
     print(f"HATA OLUŞTU: {e}")
     raise HTTPException(status_code=500, detail=str(e))


@app.get("/devices")
def list_devices():

  db = load_db()
  devices = db.get("devices", [])
  sorted_devices = sorted(devices, key=lambda d: d.get("id"))
  return sorted_devices


@app.get("/devices/{device_id}")
def get_device(device_id: int):
    db = load_db()  # Bu size {"devices": [...], "tasks": [...]} döner
    # db içindeki "devices" anahtarına erişmemiz gerekiyor
    device = next((d for d in db["devices"] if d["id"] == device_id), None)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found in DB")
    return device


@app.put("/devices/{device_id}")
def update_device(device_id: int, device_update: Device):
    db = load_db()

    for d in db["devices"]:
        if d["id"] == device_id:
            # 1. device_update'i sözlüğe çevirerek d'yi güncelle
            update_data = device_update.model_dump()
            d.update(update_data)

            # 2. Güncel veriyi kaydet
            save_db(db)

            # 3. TESTİN BEKLEDİĞİ FORMATTA DÖN:
            # Hem success dönsün hem de güncellenen 'device' verisi
            return {
                "success": True,
                "device": d
            }

    raise HTTPException(status_code=404, detail="Device not found in DB")


@app.patch("/devices/{device_id}")
def update_device_status(device_id: int, patch_data: Device):
    db = load_db()
    device = next((d for d in db["devices"] if d["id"] == device_id), None)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found in DB")
        # EN: Only allow updating the 'status' field, ignore others
        # TR: Sadece 'status' alanının güncellenmesine izin ver, diğerlerini görmezden gel
    if patch_data.status:
        device["status"] = patch_data.status
        save_db(db)
        return {"message": "Status updated successfully", "device": device}

    return {"message": "No status change provided", "device": device}


@app.post("/assign-task")
def assign_task(task: TestTask):
    result = TaskService.assign_task(task)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@app.delete("/devices/{device_id}")
def delete_device(device_id: int):
    db = load_db()
    device_to_delete = next((d for d in db["devices"] if d["id"] == device_id), None)
    if not device_to_delete:
        raise HTTPException(status_code=404, detail="Device not found in DB")
    db["devices"] = [d for d in db["devices"] if d.get("id") != device_id]
    save_db(db)
    return {"message": f"Device with ID {device_id} deleted successfully"}


@app.post("/tasks")
def create_task(task: TestTask):
    result = TaskService.assign_task(task)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result
@app.get("/tasks")
def list_tasks(device_id:int = None):
    db = load_db()
    tasks = db.get("tasks", [])
    if device_id:
        tasks = [t for t in tasks if t["device_id"] == device_id]
    return tasks

@app.put("/tasks/{task_id}")
def update_task_endpoint(task_id: int, update_data: dict):
    # EN: Call the service to update the task
    # TR: Görevi güncellemek için servisi çağır
    result = TaskService.update_task(task_id, update_data)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])
    return result

@app.delete("/tasks/{task_id}")
def delete_task_endpoint(task_id: int):
    # EN: Call the service to delete the task
    # TR: Görevi silmek için servisi çağır
    result = TaskService.delete_task(task_id)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])
    return result

@app.get("/tasks/{task_id}")
def get_task_endpoint(task_id: int):
    db = load_db()
    task = next((t for t in db.get("tasks", []) if t["task_id"] == task_id), None)
    if not task:
        # EN: This is what our test expects for a deleted task
        # TR: Testimizin silinen bir görev için beklediği hata kodu
        raise HTTPException(status_code=404, detail="Task not found")
    return task





if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
