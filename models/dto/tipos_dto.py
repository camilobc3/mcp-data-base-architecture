from typing import Annotated

from pydantic import Field


BsonInt = Annotated[int, Field(strict=True, ge=-(2**63), le=2**63 - 1)]
Limit = Annotated[int, Field(strict=True, ge=1, le=1000)]
Offset = Annotated[int, Field(strict=True, ge=0, le=2**31 - 1)]
