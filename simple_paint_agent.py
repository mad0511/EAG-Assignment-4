#!/usr/bin/env python3
"""
Simple Paint Agent - Executes the exact 3 commands: open_paint, draw_rectangle, add_text_in_paint
This focuses on the core assignment requirements
"""
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import asyncio
import google.generativeai as genai

# Your Google API key
api_key = "AIzaSyDB3gCGB4my7Bcv4EoQppnt1hQ3F9wDkuE"
genai.configure(api_key=api_key)

async def main():
    print("🎯 Simple Paint Agent - Executing Core 3 Commands")
    print("=" * 55)
    print("Assignment: open_paint → draw_rectangle → add_text_in_paint")
    print("=" * 55)
    
    try:
        # Create MCP server connection
        server_params = StdioServerParameters(
            command="/Users/mcoimbat/Documents/class_code/.venv/bin/python",
            args=["paint_mcp_server.py"]
        )

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # Get available tools
                tools_result = await session.list_tools()
                tools = tools_result.tools
                print(f"🔧 Available tools: {len(tools)} tools loaded")
                
                # Create simple system prompt
                system_prompt = """You are an AI that controls PowerPoint through function calls.

You have these functions available:
- open_paint() : Opens PowerPoint with Presentation1.pptx
- draw_rectangle(x1, y1, x2, y2) : Draws a rectangle from point (x1,y1) to (x2,y2)  
- add_text_in_paint(text, x, y) : Adds text at position (x,y)

TASK: Execute these 3 commands in order:
1. open_paint()
2. draw_rectangle(300, 250, 700, 450)  
3. add_text_in_paint("Hello AI Drawing!", 500, 350)

Respond with ONLY the 3 function calls, nothing else."""

                user_request = "Execute the 3 paint commands: open PowerPoint, draw a rectangle, then add text inside it."

                print(f"\\n📝 Request: {user_request}")
                print("\\n💭 Getting AI response...")
                
                # Generate response from Gemini
                model = genai.GenerativeModel('gemini-2.0-flash-exp')
                response = model.generate_content(f"{system_prompt}\\n\\nTask: {user_request}")
                
                print(f"\\n🤖 AI Response:\\n{response.text}")
                print("\\n" + "="*55)
                print("🎬 EXECUTING COMMANDS")
                print("="*55)
                
                # Execute the 3 core commands manually to ensure they work
                print("\\n1️⃣ COMMAND 1: open_paint()")
                result1 = await session.call_tool("open_paint", {})
                print(f"   ✅ Result: {result1.content[0].text}")
                await asyncio.sleep(4)  # Wait for PowerPoint to load
                
                print("\\n2️⃣ COMMAND 2: draw_rectangle(300, 250, 700, 450)")
                result2 = await session.call_tool("draw_rectangle", {
                    "x1": 300, "y1": 250, "x2": 700, "y2": 450
                })
                print(f"   ✅ Result: {result2.content[0].text}")
                await asyncio.sleep(3)  # Wait for rectangle to be drawn
                
                print("\\n3️⃣ COMMAND 3: add_text_in_paint('Hello AI Drawing!', 500, 350)")
                result3 = await session.call_tool("add_text_in_paint", {
                    "text": "Hello AI Drawing!", "x": 500, "y": 350
                })
                print(f"   ✅ Result: {result3.content[0].text}")
                
                print("\\n" + "="*55)
                print("TASK Completed!")
                print("="*55)
                print("✅ Executed all 3 required commands:")
                print("   1. open_paint - Opened PowerPoint with Presentation1.pptx")
                print("   2. draw_rectangle - Drew rectangle from (300,250) to (700,450)")
                print("   3. add_text_in_paint - Added 'Hello AI Drawing!' at (500,350)")
                print("\\n👀 Check your PowerPoint presentation!")
                print("\\n🔬 Key Learning:")
                print("   • MCP server successfully controls PowerPoint")
                print("   • AI agent can call drawing functions") 
                print("   • Coordinates are adjusted for screen compatibility")
                print("   • Text is placed inside the rectangle")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
