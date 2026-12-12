from unicodedata import category

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ContactRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=80)
    email: EmailStr = Field(max_length=254)
    subject: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=10, max_length=2000)

    @field_validator("name", "email", "subject", mode="before")
    @classmethod
    def validate_single_line(cls, value):
        if isinstance(value, str) and any(
            category(char) in {"Cc", "Cs"} for char in value
        ):
            raise ValueError("Invalid control character.")
        return value

    @field_validator("message", mode="before")
    @classmethod
    def validate_message(cls, value):
        if isinstance(value, str) and any(
            category(char) in {"Cc", "Cs"}
            and char not in "\n\r\t"
            for char in value
        ):
            raise ValueError("Invalid control character.")
        return value
