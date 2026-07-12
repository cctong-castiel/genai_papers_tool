from docling.document_converter import DocumentConverter

from genai_papers_tool.core.document_converter.base import BaseDocumentConverter


class DoclingConverter(BaseDocumentConverter):
    def __init__(self):
        self.converter = DocumentConverter()

    def export_to_markdown(self, source: str) -> str:
        """
        Export a document to markdown format.

        :param source (str): The source document path or URL.

        :return (str): The markdown content.
        """
        # convert the source to markdown format
        result = self.converter.convert(source)
        markdown_content = result.document.export_to_markdown()
        
        return markdown_content
    

if __name__ == "__main__":
    converter = DoclingConverter()
    source = "https://arxiv.org/pdf/2406.12120" 
    markdown_result = converter.export_to_markdown(source)
    print(markdown_result)