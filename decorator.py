"""
Decorators for MCP tools to add logging, timing, and other functionality
"""
import time
import functools
from typing import Any, Callable
from mcp.types import TextContent

def log_tool_calls(func: Callable) -> Callable:
    """Decorator to log all tool calls with timing information"""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        tool_name = func.__name__
        
        print(f"🔧 [TOOL CALL] Starting {tool_name}...")
        print(f"   Args: {args[1:] if args else 'None'}")  # Skip self
        print(f"   Kwargs: {kwargs if kwargs else 'None'}")
        
        try:
            result = await func(*args, **kwargs)
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"✅ [TOOL CALL] {tool_name} completed in {duration:.2f}s")
            if hasattr(result, 'content') and result['content']:
                print(f"   Result: {result['content'][0].text[:100]}...")
            
            return result
        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"❌ [TOOL CALL] {tool_name} failed after {duration:.2f}s: {str(e)}")
            
            # Return error as MCP response
            return {
                "content": [
                    TextContent(
                        type="text",
                        text=f"Error in {tool_name}: {str(e)}"
                    )
                ]
            }
    
    return wrapper

def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """Decorator to retry tool calls on failure"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    result = await func(*args, **kwargs)
                    
                    # Check if result indicates success
                    if hasattr(result, 'content') and result['content']:
                        content_text = result['content'][0].text
                        if not content_text.startswith('Error'):
                            return result
                    
                    # If we get here, it was an error result
                    if attempt < max_retries - 1:
                        print(f"⚠️ [RETRY] Attempt {attempt + 1} failed, retrying in {delay}s...")
                        time.sleep(delay)
                        continue
                    else:
                        return result  # Return the error result from last attempt
                        
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        print(f"⚠️ [RETRY] Attempt {attempt + 1} failed with exception: {e}")
                        print(f"      Retrying in {delay}s...")
                        time.sleep(delay)
                    else:
                        print(f"❌ [RETRY] All {max_retries} attempts failed")
            
            # If we get here, all retries failed
            return {
                "content": [
                    TextContent(
                        type="text",
                        text=f"Failed after {max_retries} attempts. Last error: {str(last_exception)}"
                    )
                ]
            }
        
        return wrapper
    return decorator

def validate_coordinates(func: Callable) -> Callable:
    """Decorator to validate coordinate parameters"""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        # Get screen size for validation
        import pyautogui
        screen_width, screen_height = pyautogui.size()
        
        # Check for coordinate parameters
        coord_params = ['x', 'y', 'x1', 'y1', 'x2', 'y2', 'rect_x1', 'rect_y1', 'rect_x2', 'rect_y2']
        
        for param, value in kwargs.items():
            if param in coord_params and isinstance(value, int):
                if 'x' in param and (value < 0 or value > screen_width):
                    print(f"⚠️ [VALIDATION] {param}={value} is outside screen width (0-{screen_width})")
                elif 'y' in param and (value < 0 or value > screen_height):
                    print(f"⚠️ [VALIDATION] {param}={value} is outside screen height (0-{screen_height})")
        
        return await func(*args, **kwargs)
    
    return wrapper

def rate_limit(calls_per_second: float = 1.0):
    """Decorator to rate limit tool calls"""
    def decorator(func: Callable) -> Callable:
        last_called = [0.0]  # Use list to make it mutable
        min_interval = 1.0 / calls_per_second
        
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            current_time = time.time()
            time_since_last = current_time - last_called[0]
            
            if time_since_last < min_interval:
                sleep_time = min_interval - time_since_last
                print(f"⏱️ [RATE LIMIT] Waiting {sleep_time:.2f}s before {func.__name__}")
                time.sleep(sleep_time)
            
            last_called[0] = time.time()
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator

# Convenience decorator that combines common functionality
def mcp_tool_enhanced(max_retries: int = 2, log: bool = True, validate_coords: bool = True):
    """Enhanced decorator that combines logging, retry, and validation"""
    def decorator(func: Callable) -> Callable:
        enhanced_func = func
        
        if validate_coords:
            enhanced_func = validate_coordinates(enhanced_func)
        
        if max_retries > 0:
            enhanced_func = retry_on_failure(max_retries)(enhanced_func)
        
        if log:
            enhanced_func = log_tool_calls(enhanced_func)
        
        return enhanced_func
    
    return decorator
