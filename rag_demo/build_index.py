from pathlib import Path

import pymupdf


def load_pdf_pages(pdf_path: Path) -> list[tuple[int, str]]:
    """返回有文本的 PDF 页面及其从 1 开始的原始页码。"""
    pages = []
    with pymupdf.open(pdf_path) as document:
        # 在跳过空文本页之前保留原始页码，供切块和问答引用使用。
        for page_number, page in enumerate(document, start=1):
            text = page.get_text().strip()
            if text:
                pages.append((page_number, text))
    return pages


if __name__ == "__main__":
    # 以脚本目录定位 PDF，避免依赖运行命令时的工作目录。
    pdf_path = Path(__file__).resolve().parent / "pdf" / "dotnet-csharp.pdf"
    pages = load_pdf_pages(pdf_path)

    print(f"提取到文本的页数：{len(pages)}")
    for page_number, text in pages[:3]:
        print(f"第 {page_number} 页：{text[:80]!r}")
    # 第 1101 页没有提取到文本，用前后两页验证原始页码没有偏移。
    print([number for number, _ in pages if 1100 <= number <= 1102])
