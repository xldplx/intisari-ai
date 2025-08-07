# intisari.ai

an ai-powered web application that generates concise summaries for long indonesian news articles.

## features

* **text summarization:** paste any indonesian news article and get a short, coherent summary.
* **web interface:** a clean, minimalistic ui for easy interaction.
* **api endpoint:** a `/summarize` endpoint to programmatically access the model.

## tech stack

* **backend:** fastapi
* **ai model:** hugging face transformers (`cahya/t5-base-indonesian-summarization-cased`)
* **frontend:** html with tailwind css
* **language:** python 3.9+

## local setup

1.  **clone the repository:**
    ```bash
    git clone [https://github.com/xldplx/intisari-ai.git](https://github.com/xldplx/intisari-ai.git)
    cd intisari-ai
    ```

2.  **create and activate a virtual environment:**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **launch the application:**
    ```bash
    uvicorn main:app --reload
    ```
    *note: the first time you run this, it will download the ai model from hugging face, which may take a few minutes.*

5.  open `http://127.0.0.1:8000` in your browser.
