"""HTTP routes. They only connect requests to the engine and the repository."""
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Request, Response, UploadFile
from sqlalchemy.exc import IntegrityError

from core.validation import validate_stay
from repositories import billing_repository as repository
from schemas.bill_schema import BillResponse, RejectResponse, StayRequest, UploadResponse
from services.billing_service import build_bill, process_csv
from services.csv_service import CsvFileError
from services.report_service import bills_to_json, rejects_to_csv, summarize

MAX_UPLOAD_BYTES = 5 * 1024 * 1024

router = APIRouter(prefix="/api")


def get_session(request: Request):
    with request.app.state.session_factory() as session:
        yield session


def attachment(content: str, media_type: str, filename: str) -> Response:
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return Response(content, media_type=media_type, headers=headers)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/upload", response_model=UploadResponse)
def upload(file: UploadFile = File(...), session=Depends(get_session)):
    filename = file.filename or "upload.csv"
    if not filename.lower().endswith(".csv"):
        raise HTTPException(400, "Please choose a .csv file.")
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "The file is larger than 5 MB.")

    try:
        bills, rejects = process_csv(data, repository.existing_booking_ids(session))
    except CsvFileError as error:
        raise HTTPException(400, str(error))

    try:
        repository.save_results(session, filename, bills, rejects)
    except IntegrityError:  # another upload saved the same ID a moment earlier
        session.rollback()
        raise HTTPException(409, "Another upload was saved at the same time. Please try again.")

    return {
        "filename": filename,
        "valid_count": len(bills),
        "rejected_count": len(rejects),
        "rejects": [{"source_file": filename, **reject} for reject in rejects],
    }


@router.post("/bill", response_model=BillResponse)
def calculate_one(stay_request: StayRequest):
    """Calculate a single bill. Nothing is saved."""
    stay, errors = validate_stay(stay_request.model_dump())
    if errors:
        raise HTTPException(422, "; ".join(errors))
    return build_bill(stay)


@router.get("/bills", response_model=list[BillResponse])
def bills(property: Optional[str] = None, search: Optional[str] = None,
          session=Depends(get_session)):
    code = None if property is None else property.strip().upper()
    return repository.list_bills(session, code, (search or "").strip())


@router.get("/bills/{booking_id:path}", response_model=BillResponse)
def bill_details(booking_id: str, session=Depends(get_session)):
    bill = repository.get_bill(session, booking_id)
    if bill is None:
        raise HTTPException(404, f"No bill found for booking ID '{booking_id}'.")
    return bill


@router.get("/rejects", response_model=list[RejectResponse])
def rejects(session=Depends(get_session)):
    return repository.list_rejects(session)


@router.get("/summary")
def summary(session=Depends(get_session)):
    return summarize(repository.list_bills(session))


@router.get("/download/bills")
def download_bills(session=Depends(get_session)):
    content = bills_to_json(repository.list_bills(session))
    return attachment(content, "application/json", "bills.json")


@router.get("/download/rejects")
def download_rejects(session=Depends(get_session)):
    columns = ("line_number", "booking_id", "reason", "source_file")
    content = rejects_to_csv(repository.list_rejects(session), columns)
    return attachment(content, "text/csv; charset=utf-8", "rejects.csv")
