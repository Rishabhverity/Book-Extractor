import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from learning_unit_exporter import export_learning_units


app = FastAPI(
    title="Learning Unit Exporter"
)

OUTPUT_FOLDER = os.getenv(
    "OUTPUT_FOLDER",
    "outputs",
)


@app.get("/")
def home():
    return {
        "message": "Learning Unit Exporter is running."
    }


@app.post("/export-learning-units")
def export_learning_units_endpoint(data: dict):
    try:
        result = export_learning_units(
            data,
            OUTPUT_FOLDER,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Export failed: {str(error)}",
        )


@app.get("/download/{file_name}")
def download_exported_file(file_name: str):
    file_path = os.path.join(
        OUTPUT_FOLDER,
        file_name,
    )

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="Exported file not found.",
        )

    return FileResponse(
        path=file_path,
        filename=file_name,
    )