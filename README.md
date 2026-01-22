# Nexus Device Management API 📱

A robust Device & Task Management API built with **FastAPI**. Designed for QA teams to manage test devices and automate task assignments.

## 🚀 Key Features
- **Smart Assignment**: Automatically assigns tasks to devices using a **Round Robin** algorithm.
- **Service Pattern**: Clean architecture separating business logic from endpoints.
- **Persistence**: File-based JSON database for lightweight data management.
- **Full Test Coverage**: Comprehensive test suite ensuring API reliability.

## 🛠️ Tech Stack
- **Backend**: Python, FastAPI, Pydantic
- **Testing**: Pytest, Requests
- **Server**: Uvicorn

## 🧪 Running Tests
The project includes an automation suite covering 12 critical scenarios:
```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload

# Run tests
pytest -v