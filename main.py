import asyncio
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph,MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

async def main():
    Gemini_API_key=os.getenv("Gemini_API_key")
    OpenWeather_Key=os.getenv("OpenWeather_Key")

    client=MultiServerMCPClient({"weather": {
     "transport":"stdio",
     "command": r"C:\Users\swapnil8251\Desktop\Data Science 2024\MCP_Intro\mcp-openweather\mcp-weather.exe",
     "args":[],
     "env": {"OWM_API_KEY": OpenWeather_Key}}})
    
    tools=await client.get_tools()

    model = ChatGroq(model="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY"), temperature=0.7)

    def call_model(state:MessagesState):
        response=model.bind_tools(tools).invoke(state['messages'])
        return {"messages":response}
    
    builder=StateGraph(MessagesState)
    builder.add_node("call_model",call_model)
    builder.add_node("tools",ToolNode(tools))

    builder.add_edge(START,'call_model')
    builder.add_conditional_edges("call_model",tools_condition)
    builder.add_edge("tools","call_model")

    graph=builder.compile()

    result=await graph.ainvoke({"messages":"whats the weather in delhi today?"})

    print(result["messages"][-1].content)


if __name__=='__main__':
    asyncio.run(main())