from fastapi import FastAPI

app = FastAPI(title="LendGuard")

@app.get("/")
def read_root():
    return {"message": "LendGuard API is running"}
