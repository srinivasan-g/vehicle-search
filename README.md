### 1. Clone the repository
```bash
git clone https://github.com/your-username/vehicle-search.git
cd vehicle-search
```

### 2. Create a virtual environment
```powershell
# On Windows PowerShell
python -m venv .venv
.venv\Scripts\activate
```

```bash
# On macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

> ✅ You should see `(.venv)` before your terminal prompt when the environment is active.

---

### 3. Install dependencies
```bash
pip install fastapi uvicorn pymongo pydantic
```

### 4. Run the FastAPI app
```bash
uvicorn app:app --reload
```

### 5. Open API Docs
- Swagger UI → [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)  

