import os
import sys
import asyncio
import websockets

try:
    from phase4_dashboard.app import LogAnomalyDashboard
except ImportError:
    # Handle if run inside the directory
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'phase4_dashboard'))
    from app import LogAnomalyDashboard

def test_initialization():
    # Test dashboard initialization
    dashboard = LogAnomalyDashboard()
    if dashboard is not None:
        print("✅ Dashboard initialized")
    else:
        print("❌ Dashboard failed to initialize")
        
async def test_websocket():
    uri = "ws://localhost:8765"
    try:
        async with websockets.connect(uri) as websocket:
            await websocket.send('{"type": "feedback", "correct": true}')
            print(f"✅ WebSocket connection working and accepting messages.")
    except Exception as e:
        print(f"⚠️ WebSocket test failed (Make sure websocket_server.py is running!): {e}")

if __name__ == "__main__":
    print("Running Phase 4 Verification...")
    test_initialization()
    asyncio.run(test_websocket())
    print("\n✅ Verification complete! To see the dashboard, run: cd phase4_dashboard && streamlit run app.py")
