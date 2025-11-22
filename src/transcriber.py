import os
import concurrent.futures
from pdf_utils import sample_random_pages, convert_pdf_to_images
from ocr_utils import generate_latex_header, transcribe_page
import numpy as np
from google import genai
from prompts import TEX_TEMPLATE

def _clean_latex_output(latex_output: str) -> str:
    latex_output = latex_output.strip()
    if latex_output.startswith("```latex"):
        latex_output = latex_output[len("```latex"):]
    if latex_output.endswith("```"):
        latex_output = latex_output[:-len("```")]
    return latex_output

class Transcriber:
    def __init__(self, model: str, pdf_path: str, output_dir: str):
        self._model = model
        # Automatically loads API key from the environment variable `GEMINI_API_KEY`.
        self._client = genai.Client()
        self._pdf_path = pdf_path
        self._output_dir = output_dir

    def _try_generate_header(
        self,
        sample_k: int,
    ) -> str:
        header_output_path = os.path.join(self._output_dir, "header.tex")
        if os.path.exists(header_output_path):
            print(f"Header already exists at {header_output_path}.")
            with open(header_output_path, "r") as f:
                return f.read()

        # Step 1: Generate Header
        print(f"Sampling {sample_k} pages for header generation...")
        sample_images = sample_random_pages(self._pdf_path, k=sample_k)
        
        print("Generating LaTeX header...")
        try:
            header = generate_latex_header(self._client, self._model, sample_images)
        except Exception as e:
            print(f"Error generating header: {e}")
            raise
            
        header = _clean_latex_output(header)

        print("Header generated.")
        print("-" * 20)
        print(header)
        print("-" * 20)

        with open(header_output_path, "w") as f:
            f.write(header)

        return header

    def _try_transcribe_page(
        self,
        header: str,
        page_idx: int,
        page_img: np.ndarray,
    ) -> str:
        output_path = os.path.join(self._output_dir, f"page_{page_idx}.tex")
        if os.path.exists(output_path):
            print(f"Page {page_idx} already transcribed at {output_path}.")
            with open(output_path, "r") as f:
                return f.read()

        print(f"Transcribing page {page_idx}...")
        page_content = None
        wait_time = 1
        num_attempts = 5
        for attempt in range(num_attempts):
            try:
                page_content = transcribe_page(self._client, self._model, page_img, header)
                break
            except Exception as e:
                print(f"Error transcribing page {page_idx + 1} on attempt {attempt + 1}: {e}")
                time.sleep(wait_time)
                wait_time *= 2
                continue
        
        if page_content is None:
            raise RuntimeError(f"Failed to transcribe page {page_idx + 1} after {num_attempts} attempts.")
        
        page_content = _clean_latex_output(page_content)

        print(f"Finished transcribing page {page_idx + 1}.")

        with open(output_path, "w") as f:
            f.write(page_content)

        return page_content

    def transcribe(self, sample_k: int):
        header = self._try_generate_header(sample_k=sample_k)
        
        all_images = convert_pdf_to_images(self._pdf_path)
        
        pages = [None] * len(all_images)
        with concurrent.futures.ThreadPoolExecutor(max_workers=64) as executor:
            futures = []
            for i, img in enumerate(all_images):
                futures.append(executor.submit(self._try_transcribe_page, header, i, img))
            
            for future in concurrent.futures.as_completed(futures):
                i = futures.index(future)
                try:
                    pages[i] = future.result()
                except RuntimeError as e:
                    print(f"Error transcribing page {i+1}: {e}")
                    pages[i] = f"% Error transcribing page {i+1}"
        
        return TEX_TEMPLATE.format(header=header, pages="\n\n".join(pages))
        
