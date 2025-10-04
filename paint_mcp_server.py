# MCP Server for PowerPoint on macOS with enhanced decorators
from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent
import subprocess
import time
import pyautogui
import os
from decorator import mcp_tool_enhanced, log_tool_calls

# instantiate an MCP server client
mcp = FastMCP("PowerPointServer")

# Global variable to track if PowerPoint is open
powerpoint_open = False

@mcp.tool()
@mcp_tool_enhanced(max_retries=2, log=True, validate_coords=False)
async def open_paint() -> dict:
    """Open PowerPoint and load Presentation1 from Documents folder"""
    global powerpoint_open
    try:
        # Path to the presentation
        presentation_path = os.path.expanduser("~/Documents/Presentation1.pptx")
        
        if os.path.exists(presentation_path):
            # Open the existing presentation
            script = f'''
            tell application "Microsoft PowerPoint"
                activate
                open POSIX file "{presentation_path}"
                delay 3
            end tell
            '''
            message = "Opened existing Presentation1.pptx from Documents folder"
        else:
            # Create new presentation and save as Presentation1
            script = '''
            tell application "Microsoft PowerPoint"
                activate
                delay 2
                make new presentation
                delay 3
                save active presentation in (path to documents folder as string) & "Presentation1.pptx"
                delay 1
            end tell
            '''
            message = "Created new Presentation1.pptx in Documents folder"
        
        result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
        time.sleep(4)  # Wait for PowerPoint to fully load
        
        powerpoint_open = True
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"PowerPoint: {message}"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error opening PowerPoint: {str(e)}"
                )
            ]
        }

@mcp.tool()
@mcp_tool_enhanced(max_retries=1, log=True, validate_coords=True)
async def draw_rectangle(x1: int, y1: int, x2: int, y2: int) -> dict:
    """Draw a rectangle in PowerPoint from (x1,y1) to (x2,y2) coordinates"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open. Please call open_paint first."
                    )
                ]
            }
        
        # Simplified and more reliable drawing approach
        screen_width, screen_height = pyautogui.size()
        
        print(f"Screen size: {screen_width}x{screen_height}")
        print(f"Requested rectangle: ({x1},{y1}) to ({x2},{y2})")
        
        # Step 1: Access Insert menu (more reliable than shortcuts)
        insert_x = 150  # Insert tab position
        insert_y = 50   # Top menu bar
        pyautogui.click(insert_x, insert_y)
        time.sleep(1.5)
        print("Clicked Insert menu")
        
        # Step 2: Click Shapes (look for it in the ribbon)
        shapes_x = 300  # Approximate shapes button location
        shapes_y = 100  # Ribbon area
        pyautogui.click(shapes_x, shapes_y)
        time.sleep(1.5)
        print("Clicked Shapes")
        
        # Step 3: Click Rectangle (usually first in basic shapes)
        rect_x = shapes_x + 20
        rect_y = shapes_y + 40
        pyautogui.click(rect_x, rect_y)
        time.sleep(1.5)
        print("Selected Rectangle shape")
        
        # Step 4: Calculate slide area (PowerPoint slide area)
        # Slide is typically in the center, but we need to be more precise
        slide_area_x = screen_width // 2 - 400  # Left edge of slide
        slide_area_y = 200  # Top of slide area (below ribbons)
        slide_width = 800   # Approximate slide width
        slide_height = 600  # Approximate slide height
        
        # Map requested coordinates to slide coordinates
        scale_x = slide_width / 800.0   # Scale to slide width
        scale_y = slide_height / 600.0  # Scale to slide height
        
        actual_x1 = slide_area_x + int(x1 * scale_x)
        actual_y1 = slide_area_y + int(y1 * scale_y)  
        actual_x2 = slide_area_x + int(x2 * scale_x)
        actual_y2 = slide_area_y + int(y2 * scale_y)
        
        print(f"Mapped coordinates: ({actual_x1},{actual_y1}) to ({actual_x2},{actual_y2})")
        
        # Step 5: Draw rectangle by clicking and dragging
        pyautogui.moveTo(actual_x1, actual_y1)
        time.sleep(0.5)
        pyautogui.mouseDown(button='left')
        time.sleep(0.3)
        pyautogui.moveTo(actual_x2, actual_y2, duration=0.8)
        pyautogui.mouseUp(button='left')
        time.sleep(2)
        
        print("Rectangle drawing completed")
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Rectangle drawn from ({actual_x1},{actual_y1}) to ({actual_x2},{actual_y2}) in PowerPoint - SUCCESS"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error drawing rectangle: {str(e)}"
                )
            ]
        }

@mcp.tool()
@mcp_tool_enhanced(max_retries=1, log=True, validate_coords=True)
async def add_text_in_paint(text: str, x: int = None, y: int = None) -> dict:
    """Add text to PowerPoint at specified coordinates"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open. Please call open_paint first."
                    )
                ]
            }
        
        # Default coordinates if not provided
        if x is None:
            x = 400
        if y is None:
            y = 300
            
        # Insert text using simplified approach
        screen_width, screen_height = pyautogui.size()
        
        print(f"Adding text: '{text}' at requested position ({x},{y})")
        
        # Step 1: Access Insert menu
        pyautogui.click(150, 50)  # Insert tab
        time.sleep(1.5)
        print("Clicked Insert menu")
        
        # Step 2: Click Text Box button (usually in the middle of ribbon)
        textbox_x = 450
        textbox_y = 100
        pyautogui.click(textbox_x, textbox_y)
        time.sleep(1.5)
        print("Clicked Text Box")
        
        # Step 3: Calculate position on slide (same mapping as rectangle)
        slide_area_x = screen_width // 2 - 400
        slide_area_y = 200
        slide_width = 800
        slide_height = 600
        
        scale_x = slide_width / 800.0
        scale_y = slide_height / 600.0
        
        actual_x = slide_area_x + int(x * scale_x)
        actual_y = slide_area_y + int(y * scale_y)
        
        print(f"Mapped text position: ({actual_x},{actual_y})")
        
        # Step 4: Click to place text box
        pyautogui.click(actual_x, actual_y, button='left')
        time.sleep(1)
        print("Placed text box")
        
        # Step 5: Type the text
        pyautogui.typewrite(text, interval=0.08)  # Slower typing for reliability
        time.sleep(1)
        print("Typed text")
        
        # Step 6: Click elsewhere to finish
        pyautogui.click(actual_x + 100, actual_y + 50, button='left')
        time.sleep(1)
        print("Text entry completed")
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Text '{text}' added at coordinates ({actual_x},{actual_y}) in PowerPoint - SUCCESS"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error adding text: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def draw_rectangle_and_add_text(text: str, rect_x1: int = 200, rect_y1: int = 200, rect_x2: int = 600, rect_y2: int = 400) -> dict:
    """Draw a rectangle and add text inside it - combined operation for PowerPoint"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open. Please call open_paint first."
                    )
                ]
            }
        
        # First draw the rectangle
        rect_result = await draw_rectangle(rect_x1, rect_y1, rect_x2, rect_y2)
        time.sleep(2)
        
        # Calculate center of rectangle for text placement
        text_x = (rect_x1 + rect_x2) // 2
        text_y = (rect_y1 + rect_y2) // 2
        
        # Then add text
        text_result = await add_text_in_paint(text, text_x, text_y)
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Rectangle drawn from ({rect_x1},{rect_y1}) to ({rect_x2},{rect_y2}) and text '{text}' added in PowerPoint Presentation1"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error in draw_rectangle_and_add_text: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def save_presentation() -> dict:
    """Save the current PowerPoint presentation"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open."
                    )
                ]
            }
        
        # Save the presentation
        pyautogui.hotkey('cmd', 's')
        time.sleep(1)
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text="Presentation1.pptx saved successfully"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error saving presentation: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def close_paint() -> dict:
    """Close the current drawing application"""
    global paint_app_open, paint_app_name
    try:
        if not paint_app_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="No drawing application is currently open."
                    )
                ]
            }
        
        # Close the application using Cmd+Q
        pyautogui.hotkey('cmd', 'q')
        time.sleep(1)
        
        # Handle save dialog if it appears
        try:
            pyautogui.press('tab')  # Focus on "Don't Save" button
            pyautogui.press('return')  # Click Don't Save
        except:
            pass  # Ignore if no save dialog appears
        
        paint_app_open = False
        app_name = paint_app_name
        paint_app_name = None
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"{app_name} closed successfully"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error closing application: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def get_screen_size() -> dict:
    """Get the current screen size for coordinate reference"""
    try:
        screen_width, screen_height = pyautogui.size()
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Screen size: {screen_width}x{screen_height} pixels"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error getting screen size: {str(e)}"
                )
            ]
        }

@log_tool_calls
@mcp.tool()
async def draw_line(x1: int, y1: int, x2: int, y2: int) -> dict:
    """Draw a line in PowerPoint from (x1,y1) to (x2,y2) coordinates"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open. Please call open_paint first."
                    )
                ]
            }
        
        # Use Insert > Shapes > Line in PowerPoint
        # Access Insert tab
        pyautogui.click(200, 100)  # Insert tab
        time.sleep(0.5)
        
        # Click on Shapes
        pyautogui.click(300, 150)  # Shapes button
        time.sleep(0.5)
        
        # Click on Line shape (usually in lines category)
        pyautogui.click(350, 200)  # Line shape
        time.sleep(0.5)
        
        # Draw the line by dragging from (x1,y1) to (x2,y2)
        pyautogui.moveTo(x1, y1)
        pyautogui.dragTo(x2, y2, duration=1.0, button='left')
        time.sleep(1)
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Line drawn from ({x1},{y1}) to ({x2},{y2}) in PowerPoint"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error drawing line: {str(e)}"
                )
            ]
        }

@log_tool_calls
@mcp.tool()
async def draw_circle(center_x: int, center_y: int, radius: int) -> dict:
    """Draw a circle in PowerPoint at center (center_x, center_y) with given radius"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open. Please call open_paint first."
                    )
                ]
            }
        
        # Calculate the bounding box for the circle
        x1 = center_x - radius
        y1 = center_y - radius
        x2 = center_x + radius
        y2 = center_y + radius
        
        # Use Insert > Shapes > Circle in PowerPoint
        # Access Insert tab
        pyautogui.click(200, 100)  # Insert tab
        time.sleep(0.5)
        
        # Click on Shapes
        pyautogui.click(300, 150)  # Shapes button
        time.sleep(0.5)
        
        # Click on Circle/Oval shape (usually in basic shapes)
        pyautogui.click(360, 180)  # Circle/Oval shape
        time.sleep(0.5)
        
        # Draw the circle by dragging to create a square bounding box
        pyautogui.moveTo(x1, y1)
        pyautogui.dragTo(x2, y2, duration=1.0, button='left')
        time.sleep(1)
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Circle drawn at center ({center_x},{center_y}) with radius {radius} in PowerPoint"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error drawing circle: {str(e)}"
                )
            ]
        }

@log_tool_calls
@mcp.tool()
async def type_on_slide(text: str, x: int = 400, y: int = 300) -> dict:
    """Type text directly on the PowerPoint slide at specified coordinates"""
    global powerpoint_open
    try:
        if not powerpoint_open:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="PowerPoint is not open. Please call open_paint first."
                    )
                ]
            }
        
        # Click on the slide area where we want to type
        pyautogui.click(x, y, button='left')
        time.sleep(0.5)
        
        # Insert text box by going to Insert > Text Box
        pyautogui.click(200, 100)  # Insert tab
        time.sleep(0.5)
        
        # Click on Text Box
        pyautogui.click(450, 150)  # Text Box button (approximate location)
        time.sleep(0.5)
        
        # Click where to place the text box
        pyautogui.click(x, y, button='left')
        time.sleep(0.5)
        
        # Type the text with proper spacing
        pyautogui.typewrite(text, interval=0.03)
        time.sleep(1)
        
        # Click elsewhere to deselect the text box
        pyautogui.click(x + 150, y + 50, button='left')
        time.sleep(0.5)
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Text '{text}' typed on slide at coordinates ({x},{y}) in PowerPoint"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error typing on slide: {str(e)}"
                )
            ]
        }

if __name__ == "__main__":
    import sys
    # Check if running with mcp dev command
    print("STARTING POWERPOINT MCP SERVER")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()  # Run without transport for dev server
    else:
        mcp.run(transport="stdio")  # Run with stdio for direct execution
