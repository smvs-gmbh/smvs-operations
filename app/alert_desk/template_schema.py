"""Template commands shared by the stateless gateway and private service."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


class TemplateCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    command: Literal["create", "update", "delete", "insert"]
    template_id: int | None = Field(None, ge=1)
    version: int | None = Field(None, ge=1)
    name: Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)] = ""
    text: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""

    @model_validator(mode="after")
    def complete(self):
        if self.command in {"create", "update"} and not (self.name and self.text):
            raise ValueError("Enter a template name and text.")
        if self.command != "create" and not (self.template_id and self.version):
            raise ValueError("Choose a current template.")
        if self.command == "create" and (
            self.template_id is not None or self.version is not None
        ):
            raise ValueError("A new template cannot specify an existing identity.")
        return self

