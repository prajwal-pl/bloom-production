from fastapi import APIRouter
from collections.abc import AsyncIterable
from fastapi.responses import StreamingResponse
from agent import computer_use_agent
from langchain_core.messages import HumanMessage
from auth import CurrentUser

router = APIRouter(
    prefix="/agent",
    tags=["agent"],
    dependencies=[CurrentUser],
    responses={404: {"description": "Not found"}},
)


@router.post("/", status_code=200)
async def run_agent(query: str):
    try:
        response = await computer_use_agent.ainvoke({"messages": [HumanMessage(query)]})
        return {"message": response["content"]}
    except Exception as e:
        return {"error": str(e)}


@router.post("/stream", status_code=200, response_class=StreamingResponse)
async def stream_agent_response(query: str) -> AsyncIterable[dict]:
    try:
        async for response in computer_use_agent.astream(
            {"messages": [HumanMessage(query)]}
        ):
            yield {"message": response["content"]}
    except Exception as e:
        yield {"error": str(e)}


@router.get("/bots")
def get_all_bots():
    return []


@router.post("/bot/new")
def create_new_bot():
    return {"message": "New bot created"}


@router.patch("/bot/{id}/edit")
def edit_bot(id: str):
    return {"message": f"Bot {id} edited"}


@router.delete("/bot/{id}/delete")
def delete_bot(id: str):
    return {"message": f"Bot {id} deleted"}
