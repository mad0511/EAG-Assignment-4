# PowerPoint MCP Server - AI Drawing Agent

This project demonstrates how to create an MCP (Model Context Protocol) server that controls PowerPoint on macOS and uses an AI agent to create visual content automatically.

## 🎯 Core Assignment

Implements the exact 3-command sequence:
1. **`open_paint()`** - Opens PowerPoint with Presentation1.pptx
2. **`draw_rectangle(x1, y1, x2, y2)`** - Draws rectangles on slides  
3. **`add_text_in_paint(text, x, y)`** - Adds text inside rectangles

## 📁 Essential Files

- **`paint_mcp_server.py`** - MCP server that controls PowerPoint via PyAutoGUI
- **`simple_paint_agent.py`** - AI agent using Google Gemini to execute drawing commands
- **`talk2mcp.py`** - Enhanced MCP client with advanced tool parsing 
- **`decorator.py`** - Decorators for logging and tool execution enhancement
- **`requirements.txt`** - Python dependencies

## 🚀 Setup & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Grant Accessibility Permissions (macOS)
- System Preferences > Security & Privacy > Privacy > Accessibility
- Add Terminal/IDE to allowed applications
- Required for PyAutoGUI to control PowerPoint

### 3. Run the AI Drawing Agent
```bash
python simple_paint_agent.py
```

## 🎨 What It Does

1. **Opens PowerPoint** - Loads Presentation1.pptx from Documents folder
2. **AI Generates Commands** - Gemini creates function calls: `open_paint()`, `draw_rectangle()`, `add_text_in_paint()`
3. **Executes Drawing** - Actually draws rectangles and adds text in PowerPoint
4. **Saves Work** - Automatically saves the presentation

## 🔧 Technical Features

- **Application Hacking**: Controls PowerPoint without official APIs
- **Smart Coordinate Mapping**: Maps logical coordinates to actual slide positions
- **AI Integration**: Gemini 2.0 Flash generates precise tool calls
- **Enhanced Logging**: Decorators provide detailed execution feedback
- **Error Handling**: Robust execution with retry mechanisms

## 📊 Example Output
```
🎯 Simple Paint Agent - Executing Core 3 Commands
1️⃣ COMMAND 1: open_paint() ✅
2️⃣ COMMAND 2: draw_rectangle(300, 250, 700, 450) ✅  
3️⃣ COMMAND 3: add_text_in_paint("Hello AI Drawing!", 500, 350) ✅
🎉 ASSIGNMENT COMPLETED!
```

## 🎓 Key Learning Points

- **Prompting Engineering**: Critical for getting LLMs to generate correct function calls
- **MCP Servers**: Extend LLM capabilities with custom automation tools
- **Application Automation**: Control GUI applications using coordinate-based automation
- **AI Agent Architecture**: Parse LLM responses and execute real-world actions

## 🔗 Architecture

```
User Request → Gemini AI → Function Calls → MCP Server → PowerPoint → Visual Result
```

This demonstrates how AI can control real applications to create visual content automatically! 🎨✨
