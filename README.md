---
title: Your Text, Your Style – PPT Generator
emoji: ✍️➡️📊
colorFrom: pink
colorTo: blue
sdk: gradio
sdk_version: 4.36.1
app_file: app.py
pinned: false
---

# Your Text, Your Style – PPT Generator

Welcome to the **PPT Generator** app, a simple yet powerful tool that converts your raw text or prose into a fully-formatted PowerPoint presentation. This app leverages the power of Large Language Models (LLMs) and your own PowerPoint templates to create polished presentations in seconds.

### **How It Works** 💡

1.  **Text Analysis**: You paste your long-form text into the app. This text, along with your optional guidance (e.g., "create a sales pitch"), is sent to an LLM (Claude 3.5 Sonnet). The LLM's job is to act as a presentation expert, intelligently breaking down your content into a structured format of slide titles and bullet points.

2.  **Style Application**: You upload a PowerPoint template (`.pptx` or `.potx`) that contains your desired visual style—fonts, colors, layouts, and even images. The app uses the `python-pptx` library to open this template and create a new presentation from it.

3.  **Content Integration**: The app takes the structured content from the LLM and populates the new presentation's slides. It intelligently applies the styles from your template, ensuring the final output matches your brand or aesthetic. The app also reuses any images found in your template, so no new images are generated via AI.

4.  **Download**: The newly created presentation file is available for you to download, ready to be used or edited further.

### **How to Use** 👇

1.  **Paste Your Text**: Enter a large block of text, which can be in a prose or markdown format.
2.  **Add Guidance (Optional)**: Provide a one-line prompt to guide the LLM's tone or structure, such as "turn this into a technical overview."
3.  **Provide API Key (Optional)**: If you're not using the pre-configured environment key, you can provide your own Anthropic API key. This key is used only for your session and is never stored.
4.  **Upload a Template**: Select and upload a PowerPoint template (`.pptx` or `.potx`) file. The app will use this file for all styling and layouts.
5.  **Click "Generate"**: The app will process your input and provide a download link for your new presentation.

### **Technical Details** 💻

* **Frontend**: Gradio
* **Backend**: Python
* **LLM**: Anthropic's Claude 3.5 Sonnet
* **PowerPoint Library**: `python-pptx`

This project is open-source and licensed under the MIT License.

How the Input Text is Parsed and Mapped to Slides
The app first sends the user's raw input text, along with any optional guidance, to a large language model (LLM), specifically Anthropic's Claude 3.5 Sonnet. The LLM is given a specific instruction set—a system prompt—that primes it to act as an expert presentation creator. The prompt directs the LLM to analyze the text, intelligently break it down, and format the output as a structured JSON object. This JSON format is crucial; it explicitly defines the title and bullet points for each slide. This method avoids rigid, fixed slide counts and allows the LLM to determine a reasonable number of slides based on the content's complexity and length. This JSON output is then parsed by the Python backend, which serves as the blueprint for building the presentation.

How the App Applies the Visual Style and Assets
Visual styling is handled by the python-pptx library. When the user uploads a PowerPoint template, the application opens it and treats it as a base. Instead of creating a presentation from scratch, it leverages the layouts, fonts, colors, and master slides already present in the template. For each slide defined in the LLM's JSON output, the app adds a new slide to the presentation using a common layout (e.g., "Title and Content"). It then populates the title and content placeholders of that new slide with the data from the JSON. To reuse images, the app scans the template file for existing picture shapes, extracts the image data, and then programmatically adds those images to the newly generated slides. This approach ensures that the final presentation closely resembles the uploaded template's look and feel without generating new images, adhering to the project's requirements.