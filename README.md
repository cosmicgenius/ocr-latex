# PDF OCR to LaTeX

This project uses Google's Gemini models to OCR PDF documents and transcribe them into LaTeX.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -e .
    ```

2.  **Environment Variables**:
    Create a `.env` file with your Gemini API key:
    ```
    GEMINI_API_KEY=your_api_key_here
    ```

## Usage

### Running the OCR

After installation, you can use the `ocr-latex` command directly:

```bash
ocr-latex dummy.pdf --sample-k 3 --model gemini-3-pro-preview
```

### Creating a Dummy PDF

To create a smaller dummy PDF from a larger one for testing:

```bash
create-dummy Altman_Kleiman_Commutative_Algebra.pdf dummy.pdf --pages 10
```

## Project Structure

-   `src/`: Source code
-   `output/`: Generated LaTeX files
-   `pyproject.toml`: Project configuration and dependencies

