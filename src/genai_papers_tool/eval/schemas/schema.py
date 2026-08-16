from pydantic import BaseModel


# Pydantic object
class GraphQueryResponse(BaseModel):
    query: str
