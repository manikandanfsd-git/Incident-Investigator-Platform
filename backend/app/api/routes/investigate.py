"""POST /api/investigate — the single business endpoint of this platform."""

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.deps import enforce_rate_limit, get_app_settings, get_investigation_service
from app.core.config import Settings
from app.core.exceptions import InvalidIncidentMetadataError, TooManyFilesError
from app.models.investigation_context import IncidentMetadata
from app.schemas.api_models import InvestigateResponse
from app.services.investigation_service import InvestigationService
from app.services.log_parsing_service import UploadedFile as DomainUploadedFile

router = APIRouter(tags=["investigation"], dependencies=[Depends(enforce_rate_limit)])

_MIN_TITLE_LENGTH = 3
_MAX_TITLE_LENGTH = 200


@router.post("/investigate", response_model=InvestigateResponse)
async def investigate_incident(
    title: str = Form(...),
    description: str | None = Form(None),
    files: list[UploadFile] = File(...),
    investigation_service: InvestigationService = Depends(get_investigation_service),
    settings: Settings = Depends(get_app_settings),
) -> InvestigateResponse:
    incident = IncidentMetadata(title=_validate_title(title), description=_clean_description(description))
    _validate_file_count(files, settings.max_files_per_request)
    uploaded_files = [
        DomainUploadedFile(filename=file.filename or "unknown", content=await file.read())
        for file in files
    ]
    return await investigation_service.investigate(incident, uploaded_files)


def _validate_file_count(files: list[UploadFile], max_files: int) -> None:
    if len(files) > max_files:
        raise TooManyFilesError(len(files), max_files)


def _validate_title(title: str) -> str:
    stripped = title.strip()
    if not (_MIN_TITLE_LENGTH <= len(stripped) <= _MAX_TITLE_LENGTH):
        raise InvalidIncidentMetadataError(
            f"Incident title must be between {_MIN_TITLE_LENGTH} and {_MAX_TITLE_LENGTH} characters."
        )
    return stripped


def _clean_description(description: str | None) -> str | None:
    if description is None:
        return None
    stripped = description.strip()
    return stripped or None
