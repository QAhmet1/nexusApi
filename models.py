from pydantic import BaseModel
from typing import Optional

# EN: Define what a 'Device' looks like
# TR: Bir 'Cihaz'ın nasıl görüneceğini tanımlıyoruz

class Device(BaseModel):
    id:int= 1
    brand:str
    model:str
    status:Optional[str] = 'Available' #default status

# EN: Define what a 'TestTask' looks like
# TR: Bir 'Test Görevi'nin şemasını oluşturuyoruz
class TestTask(BaseModel):
    task_id: Optional[int] = None
    device_id:Optional[int]= None
    tester_name:str
    test_name:str
    status:str = "Pending" # Pending, Running,Passed,Failed