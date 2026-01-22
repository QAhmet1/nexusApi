from database import load_db, save_db



class DeviceService:
    @staticmethod
    def get_all_devices():
        db = load_db()
        return db["devices"]


class TaskService:
    @staticmethod
    def get_next_device_id(db):
        # EN: Round Robin logic to select the next device
        # TR: Sıradaki cihazı seçmek için Round Robin mantığı
        devices = db.get("devices", [])
        if not devices:
            return None

        last_index = db.get("last_device_index", -1)
        next_index = (last_index + 1) % len(devices)

        db["last_device_index"] = next_index
        return devices[next_index]["id"]

    @staticmethod
    def assign_task(task_data):
        db = load_db()

        # EN: If device_id is not provided (0 or None), get next available device
        # TR: Eğer device_id belirtilmemişse, sıradaki cihazı otomatik al
        if not task_data.device_id:
            auto_id = TaskService.get_next_device_id(db)
            if auto_id is None:
                return {"success": False, "message": "No devices available!"}
            task_data.device_id = auto_id

        # EN: Find the device by ID
        # TR: ID ile cihazı bulalım
        device = next((d for d in db["devices"] if d["id"] == task_data.device_id), None)

        if device:
            # EN: Update device status and add task
            # TR: Cihaz durumunu güncelle ve görevi ekle
            device["status"] = "In use"

            # EN: Generate a task_id if it's missing
            task_dict = task_data.dict()
            if not task_dict.get("task_id"):
                existing_tasks = db.get("tasks", [])
                task_dict["task_id"] = max([t.get("task_id", 0) for t in existing_tasks] + [0]) + 1

            db["tasks"].append(task_dict)
            save_db(db)
            return {"success": True, "message": f"Task assigned to {device['model']}", "task": task_dict}

        return {"success": False, "message": "Device not found!"}
    @staticmethod
    def update_device(device_id,update_data:dict):
        db = load_db()
        for d in db["devices"]:
            if d["id"] == device_id:
                d.update(update_data)
                save_db(db)
                return {"success": True, "message": f"Device {device_id} updated"}
        return {"success": False, "message": "Device not found!"}


    @staticmethod
    def delete_device(device_id):
        db = load_db()
        # ID'si eşleşmeyenleri tut, eşleşeni dışarıda bırak (Silme mantığı)
        new_devices =[d for d in db["devices"] if d["id"] != device_id]

        if len(new_devices) == len(db["devices"]):
            return {"success": False, "message": "Device not founded"}
        db["devices"]= new_devices
        save_db(db)
        return {"success": True, "message": f"Device {device_id} deleted successfully!"}

    @staticmethod
    def update_task(task_id, task_data: dict):
        db = load_db()
        # EN: Corrected .get() usage by removing square brackets
        # TR: Köşeli parantezleri kaldırarak .get() kullanımını düzelttik
        tasks = db.get("tasks", [])

        for t in tasks:
            if t["task_id"] == task_id:
                t.update(task_data)
                save_db(db)
                # EN: Return the updated task so the test can verify it
                # TR: Testin doğrulayabilmesi için güncellenmiş taskı da dönelim
                return {"success": True, "message": f"Task {task_id} updated", "task": t}

        return {"success": False, "message": "Task not found in DB"}

    @staticmethod
    def delete_task(task_id):
        db = load_db()
        # EN: Correct access to the tasks list
        # TR: Tasks listesine doğru erişim
        current_tasks = db.get("tasks", [])

        new_tasks = [t for t in current_tasks if t.get("task_id") != task_id]

        if len(new_tasks) == len(current_tasks):
            return {"success": False, "message": "Task not found!"}

        db["tasks"] = new_tasks
        save_db(db)
        return {"success": True, "message": f"Task {task_id} deleted successfully!"}