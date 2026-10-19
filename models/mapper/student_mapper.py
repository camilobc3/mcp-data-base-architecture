from models.dto.student_dto import Student, StudentCreate
from models.entity.student_entity import StudentEntity


class StudentMapper:
    @staticmethod
    def to_entity(dto: StudentCreate, *, entity_id: int) -> StudentEntity:
        return StudentEntity(
            id=entity_id,
            name=dto.name,
            email=str(dto.email),
            age=dto.age,
            career=dto.career,
            semester=dto.semester,
        )

    @staticmethod
    def to_response_dto(entity: StudentEntity) -> Student:
        return Student.model_validate(entity)
