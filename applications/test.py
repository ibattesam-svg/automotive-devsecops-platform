from fastapi import FastAPI

app = FastAPI(title="DevSecOps API")

@app.get("/")
def home():
    return {"message": "Welcome to DevSecOps"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/security")
def security():
    return {
        "application": "DevSecOps Demo",
        "scan_status": "Completed",
        "critical_vulnerabilities": 0
    }