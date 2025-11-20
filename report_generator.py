"""
Report Generator module - Creates HTML operation guide from captured steps.
"""
import os
import base64
from datetime import datetime
from jinja2 import Template


class ReportGenerator:
    def __init__(self, template_path="templates/guide_template.html"):
        self.template_path = template_path
        
    def generate_html(self, clicks, image_filenames, output_path="output/operation_guide.html"):
        """
        Generate an HTML file with all the steps.
        
        Args:
            clicks: List of click data dictionaries
            image_filenames: List of processed image filenames
            output_path: Where to save the HTML file
        """
        # Read the template
        with open(self.template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        template = Template(template_content)
        
        # Prepare step data with base64 encoded images
        steps = []
        for i, (click, img_filename) in enumerate(zip(clicks, image_filenames), 1):
            # Read and encode image as base64
            img_path = os.path.join("output/images", img_filename)
            with open(img_path, 'rb') as img_file:
                img_data = base64.b64encode(img_file.read()).decode('utf-8')
            
            steps.append({
                'number': i,
                'timestamp': click['timestamp'].strftime('%H:%M:%S'),
                'position': f"({click['x']}, {click['y']})",
                'image_data': img_data
            })
        
        # Render the template
        html_content = template.render(
            title="操作ガイド",
            generated_at=datetime.now().strftime('%Y年%m月%d日 %H:%M:%S'),
            total_steps=len(steps),
            steps=steps
        )
        
        # Save the HTML file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path
