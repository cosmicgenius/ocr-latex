import os
import argparse
from dotenv import load_dotenv
import sys
import os

# Add the src directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from transcriber import Transcriber

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="OCR a PDF to LaTeX using Gemini.")
    parser.add_argument("pdf_path", nargs="?", default="Altman_Kleiman_Commutative_Algebra.pdf", help="Path to the PDF file.")
    parser.add_argument("--output_dir", default="output", help="Output directory.")
    parser.add_argument("--sample-k", type=int, default=10, help="Number of pages to sample for header generation.")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Gemini model to use.")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.pdf_path):
        print(f"Error: PDF file {args.pdf_path} not found.")
        return

    print(f"Processing {args.pdf_path}...")

    transcriber = Transcriber(
        model=args.model,
        pdf_path=args.pdf_path,
        output_dir=args.output_dir,
    )

    full_latex_content = transcriber.transcribe(sample_k=args.sample_k)

    output_tex_path = os.path.join(args.output_dir, "output.tex")
    
    # Save to file
    with open(output_tex_path, "w") as f:
        f.write(full_latex_content)
        
    print(f"Done! Output saved to {output_tex_path}")

if __name__ == "__main__":
    main()
