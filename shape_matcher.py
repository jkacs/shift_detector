"""
M5Stack UnitV2 Shape Matching Example

This module demonstrates shape detection and matching on the UnitV2 camera.
Supports detection of: circle, triangle, square, rectangle, pentagon

Requirements:
    - OpenCV (cv2)
    - NumPy
    - Pillow (PIL)

Usage:
    python shape_matcher.py
"""

import cv2
import numpy as np
import json
from collections import defaultdict


class ShapeMatcher:
    """
    A class to detect and classify shapes from camera frames.
    
    Supported shapes:
        - CIRCLE
        - TRIANGLE
        - SQUARE
        - RECTANGLE
        - PENTAGON
        - UNIDENTIFIED
    """
    
    SHAPE_TYPES = {
        0: "unidentified",
        1: "triangle",
        2: "square",
        3: "rectangle",
        4: "pentagon",
        5: "circle"
    }
    
    MIN_CONTOUR_AREA = 50
    VERTEX_EPSILON = 0.04
    SQUARE_ASPECT_RATIO_RANGE = (0.95, 1.05)
    
    def __init__(self, image_div=2):
        """
        Initialize ShapeMatcher.
        
        Args:
            image_div (int): Divisor for image scaling for faster processing.
                           Default: 2 (processes at half resolution)
        """
        self.image_div = image_div
        self.reference_frame = None
        self.delta_threshold = 150000
        self.motion_threshold = 50
        
    def detect_shape(self, contour):
        """
        Identify shape type based on contour vertices.
        
        Args:
            contour (np.ndarray): OpenCV contour
            
        Returns:
            int: Shape type ID (0-5)
        """
        perimeter = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, self.VERTEX_EPSILON * perimeter, True)
        num_vertices = len(approx)
        
        if num_vertices == 3:
            return 1  # TRIANGLE
        elif num_vertices == 4:
            rect = cv2.boundingRect(approx)
            aspect_ratio = float(rect[2]) / rect[3]
            
            if self.SQUARE_ASPECT_RATIO_RANGE[0] <= aspect_ratio <= self.SQUARE_ASPECT_RATIO_RANGE[1]:
                return 2  # SQUARE
            else:
                return 3  # RECTANGLE
        elif num_vertices == 5:
            return 4  # PENTAGON
        else:
            return 5  # CIRCLE
    
    def get_contour_center(self, contour):
        """
        Calculate the centroid of a contour.
        
        Args:
            contour (np.ndarray): OpenCV contour
            
        Returns:
            tuple: (center_x, center_y) coordinates
        """
        moments = cv2.moments(contour)
        if moments["m00"] != 0:
            cx = int(moments["m10"] / moments["m00"])
            cy = int(moments["m01"] / moments["m00"])
            return cx, cy
        return 0, 0
    
    def process_frame(self, frame):
        """
        Process a single frame and detect shapes.
        
        Args:
            frame (np.ndarray): Input frame (BGR format)
            
        Returns:
            dict: Detection results containing:
                - 'shapes': List of detected shapes with properties
                - 'num': Number of shapes detected
                - 'frame': Processed frame with annotations
        """
        # Initialize reference frame on first call
        if self.reference_frame is None:
            self._initialize_reference(frame)
            return {
                'shapes': [],
                'num': 0,
                'frame': frame,
                'message': 'Reference frame initialized'
            }
        
        # Resize frame for processing
        frame_resized = cv2.resize(
            frame,
            None,
            fx=1.0/self.image_div,
            fy=1.0/self.image_div,
            interpolation=cv2.INTER_AREA
        )
        
        # Convert to grayscale and apply Gaussian blur
        frame_gray = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2GRAY)
        frame_gray = cv2.GaussianBlur(frame_gray, (5, 5), 0)
        
        # Calculate frame difference
        frame_delta = cv2.absdiff(self.reference_frame, frame_gray)
        delta_sum = np.sum(frame_delta)
        
        # Create binary mask
        mask = cv2.threshold(frame_delta, self.motion_threshold, 255, cv2.THRESH_BINARY)[1]
        
        # Morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, hierarchy = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        shapes = []
        frame_annotated = frame_resized.copy()
        
        if contours:
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Skip small contours
                if area < self.MIN_CONTOUR_AREA:
                    continue
                
                # Get bounding box
                bbox = cv2.boundingRect(contour)
                x, y, w, h = bbox
                
                # Detect shape type
                shape_id = self.detect_shape(contour)
                shape_name = self.SHAPE_TYPES[shape_id]
                
                # Get centroid
                cx, cy = self.get_contour_center(contour)
                
                # Get rotation angle for rectangles/squares
                angle = 0
                if shape_id in [2, 3]:  # SQUARE or RECTANGLE
                    rect = cv2.minAreaRect(contour)
                    angle = rect[2]
                
                # Store shape information
                shape_info = {
                    'x': x * self.image_div,
                    'y': y * self.image_div,
                    'w': w * self.image_div,
                    'h': h * self.image_div,
                    'cx': cx * self.image_div,
                    'cy': cy * self.image_div,
                    'name': shape_name,
                    'area': int(area),
                    'angle': float(angle)
                }
                shapes.append(shape_info)
                
                # Draw annotations
                cv2.drawContours(frame_annotated, [contour], 0, (0, 255, 0), 2)
                
                # Prepare label text
                if shape_id in [2, 3]:  # SQUARE or RECTANGLE
                    label = f"{shape_name} {angle:.1f}°"
                else:
                    label = shape_name
                
                cv2.putText(
                    frame_annotated,
                    label,
                    (cx, cy),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 0),
                    2
                )
        
        # Update reference frame if motion is low
        if delta_sum < self.delta_threshold:
            self.reference_frame = frame_gray.copy()
        
        return {
            'shapes': shapes,
            'num': len(shapes),
            'frame': frame_annotated,
            'delta': float(delta_sum)
        }
    
    def _initialize_reference(self, frame):
        """Initialize the reference frame."""
        frame_resized = cv2.resize(
            frame,
            None,
            fx=1.0/self.image_div,
            fy=1.0/self.image_div,
            interpolation=cv2.INTER_AREA
        )
        frame_gray = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2GRAY)
        self.reference_frame = cv2.GaussianBlur(frame_gray, (5, 5), 0)
    
    def reset_reference(self):
        """Reset the reference frame."""
        self.reference_frame = None


def main():
    """
    Main function demonstrating shape detection on webcam feed.
    """
    # Initialize shape matcher
    matcher = ShapeMatcher(image_div=2)
    
    # Open camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("Shape Detection Started")
    print("Press 'r' to reset reference frame")
    print("Press 'q' to quit")
    print("-" * 50)
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Error: Failed to read frame")
                break
            
            # Process frame
            results = matcher.process_frame(frame)
            
            frame_count += 1
            
            # Display results
            if frame_count % 10 == 0:  # Print every 10 frames
                print(f"\nFrame {frame_count}")
                print(f"Shapes detected: {results['num']}")
                
                if results['num'] > 0:
                    print("Details:")
                    for i, shape in enumerate(results['shapes']):
                        print(f"  Shape {i+1}: {shape['name']}")
                        print(f"    Position: ({shape['x']}, {shape['y']})")
                        print(f"    Size: {shape['w']}x{shape['h']}")
                        print(f"    Area: {shape['area']}")
                        if shape['angle'] != 0:
                            print(f"    Angle: {shape['angle']:.1f}°")
                
                if 'delta' in results:
                    print(f"Motion delta: {results['delta']:.0f}")
            
            # Display frame
            cv2.imshow('Shape Detection', results['frame'])
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\nExiting...")
                break
            elif key == ord('r'):
                matcher.reset_reference()
                print("Reference frame reset")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("Camera released")


if __name__ == "__main__":
    main()