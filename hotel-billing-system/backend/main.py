"""FastAPI application. Run from the backend folder:  uvicorn main:app --reload"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from api.routes import router
from database.connection import create_session_factory


def create_app(database_path=None) -> FastAPI:
    app = FastAPI(title="KRIMSON Hotel Billing API")
    app.state.session_factory = create_session_factory(database_path)
    app.include_router(router)

    @app.exception_handler(RequestValidationError)
    def invalid_request(request: Request, error: RequestValidationError):
        problems = "; ".join(f"{item['loc'][-1]}: {item['msg']}" for item in error.errors())
        return JSONResponse({"detail": f"Invalid request - {problems}"}, status_code=422)

    @app.exception_handler(SQLAlchemyError)
    def database_error(request: Request, error: SQLAlchemyError):
        return JSONResponse({"detail": "Database error. Nothing was saved."}, status_code=500)

    return app


app = create_app()
