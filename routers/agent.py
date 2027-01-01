from fastapi import APIRouter
from agent import computer_use_agent
from langchain_core.messages import HumanMessage

router = APIRouter(
    prefix="/agent",
    tags=["agent"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", status_code=200)
async def run_agent(query: str):
    try:
        response = await computer_use_agent.ainvoke({"messages": [HumanMessage(query)]})
        return {"message": response["content"]}
    except Exception as e:
        return {"error": str(e)}


@router.post("/stream", status_code=200)
async def stream_agent_response(query: str):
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
