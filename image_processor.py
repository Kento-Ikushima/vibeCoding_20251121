"""
Image Processor module - Handles drawing highlights on screenshots.
"""
from PIL import Image, ImageDraw
import os


class ImageProcessor:
    def __init__(self, output_dir="output/images"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def process_and_save(self, image, x, y, index):
        """
        Draw a highlight at the click position and save the image.
        
        Args:
            image: PIL Image object
            x, y: Click coordinates
            index: Step number (for filename)
            
        Returns:
            Filename of the saved image
        """
        # Create a copy to avoid modifying the original
        img_copy = image.copy()
        draw = ImageDraw.Draw(img_copy)
        
        # Draw a red rectangle centered at the click position
        box_size = 60
        half_size = box_size // 2
        
        # Rectangle coordinates
        left = x - half_size
        top = y - half_size
        right = x + half_size
        bottom = y + half_size
        
        # Draw outer red rectangle (thick border)
        for i in range(4):
            draw.rectangle(
                [left - i, top - i, right + i, bottom + i],
                outline='red',
                width=1
            )
        
        # Draw a small circle at the exact click point
        circle_radius = 8
        draw.ellipse(
            [x - circle_radius, y - circle_radius, 
             x + circle_radius, y + circle_radius],
            fill='red',
            outline='white',
            width=2
        )
        
        # Save the processed image
        filename = f"step_{index:03d}.png"
        filepath = os.path.join(self.output_dir, filename)
        img_copy.save(filepath, 'PNG')
        
        return filename
    
    def clear_output_dir(self):
        """Clear all images from the output directory."""
        if os.path.exists(self.output_dir):
            for file in os.listdir(self.output_dir):
                if file.endswith('.png'):
                    os.remove(os.path.join(self.output_dir, file))
