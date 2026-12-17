import pymupdf
import pickle
import platform
from importlib.metadata import version

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer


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


def clean(text: str) -> str:
    """移除文本中的空行和换行符。"""
    #  Windows 风格的换行符 \r\n（回车+换行）替换为 \n（换行）
    #  老式 Mac OS（Mac OS 9 及更早版本）的换行风格\r，替换为 \n（换行）
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    # 只删除已经确认的固定提示语，按整行匹配
    noise_line = {"告知我们有关下载 PDF 体验的信息。"}

    kept_lines = []
    for line in text.split('\n'):
        if line.strip() in noise_line:
            continue
        kept_lines.append(line)
    return '\n'.join(kept_lines)


def split_text(text: str) -> list[str]:
    """将文本按段落切块。"""
    chunks_list = []
    if not text.strip():
        return chunks_list

    start = 0
    while start < len(text):
        end = start + 500
        chunks_list.append(text[start:end])

        if end >= len(text):
            break
        start += 500 - 80
    return chunks_list


def build_chunks(pages: list[tuple[int, str]]) -> list[dict[str, int | str]]:
    """将 PDF 页面按段落切块。"""
    chunks = []
    for page_number, raw_text in pages:
        for chunk_number, chunk_text in enumerate(split_text(clean(raw_text)), start=1):
            chunks.append({
                'chunk_id': f'p{page_number:04d}_{chunk_number:02d}',
                'page': page_number,
                'chunk': chunk_text,
            })
    return chunks


def save_index(
        index_path: Path,
        vectorizer: TfidfVectorizer,
        index_matrix: list[list[float]],
        chunks: list[dict],
) -> None:
    """同一次构建保存到文件。"""
    data = {
        "vectorizer": vectorizer,       # 文本向量化器，用于将文本转换为 TF-IDF 矩阵
        "index_matrix": index_matrix,   # 文档 × 词项的 TF-IDF 矩阵
        "chunks": chunks,               # 文本切块及元数据（chunk_id、页码、文本内容）
        "build_info": {                 # 构建环境元信息（便于版本追溯）
            "os": platform.system(),
            "python": platform.python_version(),
            "pynupdf": version("pymupdf"),
            "sklearn": version("scikit-learn"),
        },
    }

    # w =>  write，文件不存在则创建，存在则覆盖
    # b =>  binary，二进制模式，因为 pickle 序列化的结果是二进制数据
    with index_path.open("wb") as file:
        pickle.dump(data, file)


if __name__ == "__main__":

    # 以脚本目录定位 PDF，避免依赖运行命令时的工作目录。
    pdf_path = Path(__file__).resolve().parent / "pdf" / "dotnet-csharp.pdf"
    pages = load_pdf_pages(pdf_path)

    print(f"提取到文本的页数：{len(pages)}")
    for page_number, text in pages[:3]:
        print(f"第 {page_number} 页：{text[:80]!r}")
    # 第 1101 页没有提取到文本，用前后两页验证原始页码没有偏移。
    print([number for number, _ in pages if 1100 <= number <= 1102])


    raw = '告知我们有关下载 PDF 体验的信息。\r\nC# 文档\r\n    int count = 1;'
    assert clean(raw) == 'C# 文档\n    int count = 1;'


    text = "A" * 420 + "B" * 80
    assert split_text(text) == [text]

    chunks = split_text(text + "C")
    assert [len(chunk) for chunk in chunks] == [500, 81]
    assert chunks[0][-80:] == chunks[1][:80] == "B" * 80


    pdf_chunks = build_chunks(pages)

    page_4_ids = [chunk["chunk_id"] for chunk in pdf_chunks if chunk["page"] == 4]
    page_5_ids = [chunk["chunk_id"] for chunk in pdf_chunks if chunk["page"] == 5]

    print(f"第 4 页：{page_4_ids}")
    print(f"第 5 页首块：{page_5_ids[:1]}")

    assert page_4_ids == ['p0004_01', 'p0004_02']
    assert page_5_ids[:1] == ['p0005_01']


    # 按原顺序取出正文，保证矩阵第 i 行对应 pdf_chunks[i]
    texts = [chunk["chunk"] for chunk in pdf_chunks]

    vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 4))
    index_matrix = vectorizer.fit_transform(texts)

    # 查询沿用建索引的词表与IDF权重
    query_vector = vectorizer.transform(['C# 中 async 和 await 如何使用？'])

    print(f'索引矩阵：{index_matrix.shape}')
    print(f'查询向量：{query_vector.shape}')

    assert index_matrix.shape[0] == len(pdf_chunks) == 3448
    assert query_vector.shape == (1, index_matrix.shape[1])
    assert query_vector.nnz > 0


    index_path = Path(__file__).resolve().parent / "data" / "index.pkl"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    save_index(index_path, vectorizer, index_matrix, pdf_chunks)
    print(f"索引已保存：{index_path}")