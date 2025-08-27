from io import BytesIO
import os
import tempfile
import json
from anthropic import Anthropic
import gradio as gr
from pptx import Presentation
from pptx.util import Inches

# Anthropic API credentials from environment variables
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = "claude-3-5-sonnet-20241022"


def get_slide_content(text, guidance, api_key):
    """
    Analyzes input text using the Anthropic API and returns a structured JSON
    of slide content.
    """
    # Use the user-provided key if available, otherwise fall back to the one from secrets
    used_api_key = api_key if api_key else os.getenv("ANTHROPIC_API_KEY")

    if not used_api_key:
        raise gr.Error("No Anthropic API key found. Please enter one or set the ANTHROPIC_API_KEY secret in your Space settings.")

    try:
        local_client = Anthropic(api_key=used_api_key)

        prompt = f"""You are a professional presentation creator. Analyze the following text and create a structured JSON object for a PowerPoint presentation.
Each slide should be an object with a 'title' and 'content' (an array of bullet points).
The number of slides should be appropriate for the content's length and complexity.
Follow this guidance for the tone and structure: "{guidance}".
Here is the text:
{text}
Return only the JSON object, nothing else.
"""

        message = local_client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=4096,
            system="You are a helpful AI assistant that specializes in creating presentation content.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        response_text = message.content[0].text.strip()

        # Clean up common markdown formatting that might wrap the JSON
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        return json.loads(response_text)

    except Exception as e:
        print(f"Error calling Anthropic API: {e}")
        raise gr.Error(f"Error generating slide content. Please check your API key and input. Details: {e}")

def create_presentation(template_path, slide_data, output_path):
    """
    Creates a new presentation based on a template and slide content.
    """
    try:
        prs = Presentation(template_path)
        title_content_layout = prs.slide_layouts[1]  # Title and Content

        # Reuse images from the template
        template_images = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if not shape.has_table and not shape.has_text_frame:
                    if hasattr(shape, 'image'):
                        template_images.append(shape.image.blob)

        # Loop through slide data
        for i, slide_info in enumerate(slide_data):
            slide = prs.slides.add_slide(title_content_layout)
            title = slide.shapes.title
            body = slide.placeholders[1]

            title.text = slide_info.get("title", "No Title")

            tf = body.text_frame
            tf.clear()

            for bullet_point in slide_info.get("content", []):
                p = tf.add_paragraph()
                p.text = bullet_point
                p.level = 0

            if i == 0 and template_images:
                slide.shapes.add_picture(
                    BytesIO(template_images[0]), Inches(6), Inches(1.5), height=Inches(3.5)
                )

        prs.save(output_path)
        return output_path

    except Exception as e:
        print(f"Error creating presentation: {e}")
        raise gr.Error(f"Error creating the presentation file. Details: {e}")

def generate_ppt(text_input, guidance_input, api_key_input, template_file):
    """
    Main function to orchestrate the generation process.
    """
    if not text_input:
        raise gr.Error("Please provide some text to generate a presentation.")
    if not template_file:
        raise gr.Error("Please upload a PowerPoint template file.")

    try:
        slide_data = get_slide_content(text_input, guidance_input, api_key_input)

        with tempfile.NamedTemporaryFile(suffix=".pptx", delete=False) as tmp:
            output_path = tmp.name


        slide_data = get_slide_content(text_input, guidance_input, api_key_input)

        # 🔧 Handle case: Claude returns {"slides": [...]}
        if isinstance(slide_data, dict) and "slides" in slide_data:
            slide_data = slide_data["slides"]

        # 🔧 Now sanitize into list[dict]
        if isinstance(slide_data, list):
            fixed_slide_data = []
            for i, slide in enumerate(slide_data):
                if isinstance(slide, str):
                    fixed_slide_data.append({
                        "title": f"Slide {i+1}",
                        "content": [slide]
                    })
                elif isinstance(slide, dict):
                    fixed_slide_data.append(slide)
                else:
                    raise gr.Error(f"Unexpected slide format: {slide}")
            slide_data = fixed_slide_data
        else:
            raise gr.Error(f"Slide data is not a list or valid JSON. Got: {type(slide_data)}")

        create_presentation(template_file.name, slide_data, output_path)
        return output_path

    except Exception as e:
        if 'output_path' in locals() and os.path.exists(output_path):
            os.remove(output_path)
        raise e

# Gradio Interface
with gr.Blocks(title="Auto-Generate Presentation") as demo:
    gr.Markdown("# Your Text, Your Style – Auto-Generate a Presentation ✍️➡️📊")
    gr.Markdown("Transform your long-form text into a fully-formatted PowerPoint presentation.")

    with gr.Row():
        with gr.Column(scale=2):
            text_input = gr.Textbox(
                lines=15,
                label="Input Text (Markdown or Prose)",
                placeholder="Paste your text here. The LLM will break it down into slides."
            )
            guidance_input = gr.Textbox(
                label="Optional Guidance",
                placeholder="e.g., 'turn into an investor pitch deck', 'create a technical overview for developers'"
            )
            api_key_input = gr.Textbox(
                label="Anthropic API Key (or leave blank to use your environment key)",
                type="password",
                info="This key is used only for this session and is never stored."
            )

        with gr.Column(scale=1):
            template_file = gr.File(
                label="Upload PowerPoint Template (.pptx or .potx)",
                type="filepath",
                file_types=[".pptx", ".potx"]
            )
            generate_btn = gr.Button("Generate Presentation", variant="primary")

    output_file = gr.File(label="Download your new Presentation")

    generate_btn.click(
        fn=generate_ppt,
        inputs=[text_input, guidance_input, api_key_input, template_file],
        outputs=output_file
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
