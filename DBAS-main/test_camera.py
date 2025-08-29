#!/usr/bin/env python3
"""
Simple camera test to verify camera functionality
"""
import cv2
import time

def test_camera():
    """Test camera access and functionality"""
    print("🎥 Testing camera access...")
    
    # Try different camera indices
    for camera_id in range(4):
        print(f"  - Trying camera index {camera_id}...")
        cap = cv2.VideoCapture(camera_id)
        
        if cap.isOpened():
            print(f"  ✅ Camera {camera_id} opened successfully")
            
            # Try to read a frame
            ret, frame = cap.read()
            if ret:
                print(f"  ✅ Successfully read frame: {frame.shape}")
                print(f"  📏 Resolution: {frame.shape[1]}x{frame.shape[0]}")
                
                # Test for a few frames
                for i in range(5):
                    ret, frame = cap.read()
                    if ret:
                        print(f"  📸 Frame {i+1}: OK")
                    else:
                        print(f"  ❌ Frame {i+1}: Failed")
                        break
                    time.sleep(0.1)
                
                cap.release()
                print(f"  🎯 Camera {camera_id} is working properly!")
                return camera_id
            else:
                print(f"  ❌ Camera {camera_id} opened but cannot read frames")
                cap.release()
        else:
            print(f"  ❌ Cannot open camera {camera_id}")
    
    print("  ❌ No working cameras found")
    return None

if __name__ == "__main__":
    working_camera = test_camera()
    if working_camera is not None:
        print(f"\n✅ Camera test successful! Use camera index: {working_camera}")
    else:
        print("\n❌ Camera test failed! No working cameras found.")
        print("   Please check:")
        print("   - Camera is connected")
        print("   - Camera drivers are installed")
        print("   - No other applications are using the camera")
        print("   - Camera permissions are granted")
