import io
import json
import numpy as np
import logging
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, Response
from transformers import pipeline

# set up logging to see model download progress
logging.basicConfig(level=logging.INFO)

# initialize the fastapi application.
app = FastAPI()

# --- load the ai model ---
# this uses a pre-trained model from hugging face.
# the first time you run this, it will download the model (it's a few hundred mb).
summarizer = None

@app.on_event("startup")
def load_model():
    """
    load the summarization model from hugging face when the server starts.
    """
    global summarizer
    try:
        print("--> loading summarization model...")
        # we use a model specifically trained for indonesian news.
        summarizer = pipeline("summarization", model="cahya/t5-base-indonesian-summarization-cased")
        print("--> model loaded successfully.")
    except Exception as e:
        print(f"--> error loading model: {e}")

# --- api endpoints ---
@app.post("/summarize")
async def summarize_text(text: str = Form(...)):
    # this is the main endpoint that receives text and returns a summary.
    if not summarizer:
        raise HTTPException(status_code=500, detail="model isn't loaded.")
    if not text or len(text.strip()) < 100: # require a minimum length for meaningful summary
        raise HTTPException(status_code=400, detail="please provide at least 100 characters of text to summarize.")

    try:
        # generate the summary.
        summary = summarizer(text, max_length=150, min_length=30, do_sample=False)
        return {"summary": summary[0]['summary_text']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"error during summarization: {e}")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    # this serves the main html page for our app.
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Intisari.AI</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
        <style>
            body { 
                font-family: 'JetBrains Mono', monospace; 
                background-color: #ffffff; 
                color: #111827;
            }
            .loader {
                border: 3px solid #e5e7eb;
                border-top: 3px solid #111827;
                border-radius: 50%;
                width: 24px;
                height: 24px;
                animation: spin 1s linear infinite;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            textarea:focus {
                outline: none;
                border-color: #111827;
                box-shadow: 0 0 0 1px #111827;
            }
        </style>
    </head>
    <body class="flex flex-col items-center min-h-screen p-4 pt-12 md:pt-16">

        <div class="w-full max-w-2xl">
            <header class="text-center mb-8">
                <h1 class="text-3xl font-bold text-gray-900">Intisari.AI</h1>
                <p class="text-gray-500 text-sm mt-2">indonesian news article summarizer</p>
            </header>

            <main>
                <form id="summarize-form" class="space-y-4">
                    <div>
                        <textarea id="text-input" name="text" rows="12" class="w-full p-4 border border-gray-300 rounded-lg transition-colors duration-200 focus:border-gray-900 bg-gray-50" placeholder="paste your article text here..."></textarea>
                    </div>
                    <div class="flex justify-end">
                        <button type="submit" class="bg-gray-900 text-white font-semibold py-2 px-6 rounded-lg hover:bg-gray-700 transition-colors duration-200 flex items-center disabled:bg-gray-400">
                            <span id="button-text">summarize</span>
                            <div id="loader" class="loader ml-3 hidden"></div>
                        </button>
                    </div>
                </form>

                <div id="result-container" class="hidden mt-8">
                    <div class="border-t border-gray-200 pt-6">
                        <h3 class="font-bold text-lg text-gray-900">summary:</h3>
                        <div id="summary-output" class="mt-3 p-4 bg-gray-50 rounded-lg border text-gray-700 leading-relaxed"></div>
                    </div>
                </div>
                <div id="error-message" class="hidden mt-4 p-3 bg-red-50 text-red-700 text-sm rounded-lg"></div>
            </main>
        </div>

        <footer class="text-center mt-12 text-gray-400 text-xs">
            <p>a project by <a href="https://github.com/xldplx" target="_blank" class="underline hover:text-gray-800">xldplx</a></p>
        </footer>

        <script>
            document.addEventListener('DOMContentLoaded', () => {
                const form = document.getElementById('summarize-form');
                const resultContainer = document.getElementById('result-container');
                const summaryOutput = document.getElementById('summary-output');
                const errorMessage = document.getElementById('error-message');
                const loader = document.getElementById('loader');
                const buttonText = document.getElementById('button-text');
                const submitButton = form.querySelector('button');

                form.addEventListener('submit', async (e) => {
                    e.preventDefault();
                    
                    loader.classList.remove('hidden');
                    buttonText.textContent = 'processing...';
                    submitButton.disabled = true;
                    
                    resultContainer.classList.add('hidden');
                    errorMessage.classList.add('hidden');

                    const formData = new FormData(form);

                    try {
                        const response = await fetch('/summarize', {
                            method: 'POST',
                            body: formData
                        });

                        if (!response.ok) {
                            const err = await response.json();
                            throw new Error(err.detail || 'an unknown error occurred');
                        }

                        const data = await response.json();
                        summaryOutput.textContent = data.summary;
                        resultContainer.classList.remove('hidden');

                    } catch (error) {
                        errorMessage.textContent = `error: ${error.message}`;
                        errorMessage.classList.remove('hidden');
                    } finally {
                        loader.classList.add('hidden');
                        buttonText.textContent = 'summarize';
                        submitButton.disabled = false;
                    }
                });
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
