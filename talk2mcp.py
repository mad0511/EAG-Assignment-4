"""
Enhanced MCP Client with better tool execution and response handling
This is an improved version that provides more sophisticated interaction with MCP servers
"""
import os
import asyncio
import json
import re
from typing import Dict, List, Any, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import google.generativeai as genai

class MCPClient:
    """Enhanced MCP Client with better tool management"""
    
    def __init__(self, server_command: str, server_args: List[str], api_key: str):
        self.server_command = server_command
        self.server_args = server_args
        self.api_key = api_key
        self.session = None
        self.tools = {}
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    async def connect(self) -> bool:
        """Connect to the MCP server and initialize session"""
        try:
            server_params = StdioServerParameters(
                command=self.server_command,
                args=self.server_args
            )
            
            self.stdio_client = stdio_client(server_params)
            self.read, self.write = await self.stdio_client.__aenter__()
            self.session = ClientSession(self.read, self.write)
            await self.session.__aenter__()
            await self.session.initialize()
            
            # Load available tools
            tools_result = await self.session.list_tools()
            self.tools = {tool.name: tool for tool in tools_result.tools}
            
            print(f"🔗 Connected to MCP server")
            print(f"🔧 Available tools: {list(self.tools.keys())}")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to MCP server: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from the MCP server"""
        try:
            if self.session:
                await self.session.__aexit__(None, None, None)
            if hasattr(self, 'stdio_client'):
                await self.stdio_client.__aexit__(None, None, None)
            print("🔌 Disconnected from MCP server")
        except Exception as e:
            print(f"⚠️ Error during disconnect: {e}")
    
    def create_system_prompt(self) -> str:
        """Create a system prompt with available tools"""
        tools_description = []
        for tool_name, tool in self.tools.items():
            params = tool.inputSchema
            desc = getattr(tool, 'description', 'No description available')
            
            # Format parameters
            if 'properties' in params:
                param_details = []
                for param_name, param_info in params['properties'].items():
                    param_type = param_info.get('type', 'unknown')
                    param_desc = param_info.get('description', '')
                    required = param_name in params.get('required', [])
                    req_str = " (required)" if required else " (optional)"
                    param_details.append(f"    {param_name} ({param_type}){req_str}: {param_desc}")
                params_str = "\\n".join(param_details) if param_details else "    No parameters"
            else:
                params_str = "    No parameters"
            
            tools_description.append(f"  {tool_name}():\\n    {desc}\\n    Parameters:\\n{params_str}")
        
        return f"""You are an AI assistant that controls applications through MCP (Model Context Protocol) tools.

AVAILABLE TOOLS:
{chr(10).join(tools_description)}

CRITICAL INSTRUCTIONS:
1. You MUST use these tools by including exact function calls in your response
2. Use this EXACT format: tool_name(parameter1=value1, parameter2=value2)
3. Always provide realistic parameter values, never use placeholders
4. For coordinates, use values appropriate for typical screens (e.g., 100-800 for x, 100-600 for y)
5. When working with presentations/documents, always start by opening them first
6. Provide clear, informative text content, not generic placeholders

RESPONSE FORMAT:
Include the exact tool calls you want to execute, like:
open_paint()
draw_rectangle(x1=100, y1=100, x2=500, y2=300)
add_text_in_paint(text="Your specific content here", x=200, y=150)

Now respond to user requests by including the necessary tool calls."""

    def extract_tool_calls(self, response_text: str) -> List[Dict[str, Any]]:
        """Extract tool calls from LLM response using improved parsing"""
        tool_calls = []
        
        # Look for tool calls in code blocks first
        code_block_pattern = r'```(?:tool_code\n)?([^`]+)```'
        code_blocks = re.findall(code_block_pattern, response_text)
        
        search_text = response_text
        if code_blocks:
            # If we found code blocks, search within them
            search_text = '\n'.join(code_blocks)
        
        # Pattern to match function calls with parameters - more flexible
        pattern = r'(\w+)\s*\(\s*([^)]*)\s*\)'
        matches = re.finditer(pattern, search_text, re.MULTILINE | re.DOTALL)
        
        for match in matches:
            func_name = match.group(1)
            params_str = match.group(2).strip()
            
            # Only process if it's a known tool
            if func_name in self.tools:
                params = {}
                
                if params_str:
                    # Enhanced parameter parsing
                    # Handle both key=value and positional parameters
                    
                    # First, try to split by commas while respecting quotes
                    param_parts = []
                    current_part = ""
                    in_quotes = False
                    quote_char = None
                    paren_depth = 0
                    
                    for char in params_str:
                        if char in ['"', "'"] and (not in_quotes or char == quote_char):
                            if not in_quotes:
                                in_quotes = True
                                quote_char = char
                            else:
                                in_quotes = False
                                quote_char = None
                            current_part += char
                        elif char == "(" and not in_quotes:
                            paren_depth += 1
                            current_part += char
                        elif char == ")" and not in_quotes:
                            paren_depth -= 1
                            current_part += char
                        elif char == "," and not in_quotes and paren_depth == 0:
                            if current_part.strip():
                                param_parts.append(current_part.strip())
                            current_part = ""
                        else:
                            current_part += char
                    
                    # Add the last part
                    if current_part.strip():
                        param_parts.append(current_part.strip())
                    
                    # Process each parameter part
                    for i, param_part in enumerate(param_parts):
                        if "=" in param_part and not param_part.startswith('"') and not param_part.startswith("'"):
                            # Named parameter: key=value
                            key, value = param_part.split("=", 1)
                            key = key.strip()
                            value = value.strip()
                            
                            # Clean up the value
                            if value.startswith('"') and value.endswith('"'):
                                params[key] = value[1:-1]
                            elif value.startswith("'") and value.endswith("'"):
                                params[key] = value[1:-1]
                            elif value.isdigit() or (value.startswith('-') and value[1:].isdigit()):
                                params[key] = int(value)
                            elif '.' in value and value.replace('.', '').replace('-', '').isdigit():
                                params[key] = float(value)
                            elif value.lower() in ["true", "false"]:
                                params[key] = value.lower() == "true"
                            else:
                                params[key] = value
                        else:
                            # Positional parameter - map to expected parameter names
                            value = param_part.strip()
                            
                            # Remove quotes if present
                            if value.startswith('"') and value.endswith('"'):
                                value = value[1:-1]
                            elif value.startswith("'") and value.endswith("'"):
                                value = value[1:-1]
                            
                            # Map positional parameters based on tool signature
                            tool_schema = self.tools[func_name].inputSchema
                            if 'properties' in tool_schema:
                                param_names = list(tool_schema['properties'].keys())
                                if i < len(param_names):
                                    param_name = param_names[i]
                                    
                                    # Convert type if needed
                                    param_type = tool_schema['properties'][param_name].get('type', 'string')
                                    if param_type == 'integer' and value.isdigit():
                                        value = int(value)
                                    elif param_type == 'number' and value.replace('.', '').isdigit():
                                        value = float(value)
                                    
                                    params[param_name] = value
                
                tool_calls.append({
                    "name": func_name,
                    "params": params
                })
        
        return tool_calls

    async def execute_tool_calls(self, tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Execute a list of tool calls"""
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            params = tool_call["params"]
            
            print(f"🔧 Executing {tool_name}({params})")
            
            try:
                result = await self.session.call_tool(tool_name, params)
                results.append({
                    "tool": tool_name,
                    "success": True,
                    "result": result,
                    "message": result.content[0].text if result.content else "No content"
                })
                print(f"✅ {tool_name}: {result.content[0].text}")
                
                # Add delay between tool calls
                await asyncio.sleep(1)
                
            except Exception as e:
                error_msg = str(e)
                results.append({
                    "tool": tool_name,
                    "success": False,
                    "error": error_msg,
                    "message": f"Error in {tool_name}: {error_msg}"
                })
                print(f"❌ {tool_name}: {error_msg}")
        
        return results

    async def process_request(self, user_request: str) -> Dict[str, Any]:
        """Process a user request end-to-end"""
        print(f"🤖 Processing request: {user_request}")
        
        # Generate system prompt
        system_prompt = self.create_system_prompt()
        
        # Get LLM response
        print("💭 Asking AI to generate tool calls...")
        full_prompt = f"{system_prompt}\\n\\nUser Request: {user_request}"
        
        try:
            response = self.model.generate_content(full_prompt)
            print(f"🤖 AI Response:\\n{response.text}")
            
            # Extract tool calls
            tool_calls = self.extract_tool_calls(response.text)
            print(f"🔍 Extracted {len(tool_calls)} tool calls: {[tc['name'] for tc in tool_calls]}")
            
            if not tool_calls:
                return {
                    "success": False,
                    "message": "No valid tool calls found in AI response",
                    "ai_response": response.text,
                    "tool_calls": [],
                    "results": []
                }
            
            # Execute tool calls
            print("🎬 Executing tool calls...")
            results = await self.execute_tool_calls(tool_calls)
            
            # Summarize results
            successful_calls = [r for r in results if r["success"]]
            failed_calls = [r for r in results if not r["success"]]
            
            return {
                "success": len(failed_calls) == 0,
                "message": f"Executed {len(successful_calls)}/{len(results)} tools successfully",
                "ai_response": response.text,
                "tool_calls": tool_calls,
                "results": results,
                "successful_count": len(successful_calls),
                "failed_count": len(failed_calls)
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error processing request: {str(e)}",
                "ai_response": None,
                "tool_calls": [],
                "results": [],
                "error": str(e)
            }

async def main():
    """Demo of the enhanced MCP client"""
    print("🚀 Enhanced MCP Client Demo")
    print("=" * 40)
    
    # Initialize client
    client = MCPClient(
        server_command="/Users/mcoimbat/Documents/class_code/.venv/bin/python",
        server_args=["paint_mcp_server.py"],
        api_key="AIzaSyDB3gCGB4my7Bcv4EoQppnt1hQ3F9wDkuE"
    )
    
    try:
        # Connect to server
        if not await client.connect():
            return
        
        # Test requests
        test_requests = [
            "Open PowerPoint and create a visual answer to: What are the benefits of AI?",
            "Draw a rectangle and add text explaining machine learning basics",
            "Create a slide about the future of technology with a rectangle and descriptive text"
        ]
        
        for i, request in enumerate(test_requests, 1):
            print(f"\\n{'='*60}")
            print(f"🧪 TEST {i}: {request}")
            print('='*60)
            
            result = await client.process_request(request)
            
            if result["success"]:
                print(f"✅ Request completed successfully!")
                print(f"   Tools executed: {result['successful_count']}")
            else:
                print(f"❌ Request failed: {result['message']}")
                if result['failed_count'] > 0:
                    print(f"   Failed tools: {result['failed_count']}")
            
            # Wait between tests
            if i < len(test_requests):
                input("\\n⏸️ Press Enter to continue to next test...")
        
        print("\\n🎉 All tests completed!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
