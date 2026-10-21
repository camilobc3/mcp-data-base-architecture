from models.dto.common_dto import DTOBase


class StudentEntradaDTO(DTOBase):
    name: str
    email: str
    age: int
    career: str | None = None
    semester: int | None = None
    resume_path: str | None = None
    created_at: str | None = None
