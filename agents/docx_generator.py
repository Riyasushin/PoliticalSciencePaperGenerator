"""Part 3: DOCX Format Output Layer - Generate formatted document."""

import os
from typing import List, Optional
from datetime import datetime

from docx import Document
from docx.shared import Pt, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from .base_agent import BaseAgent, console
from .writer_agent import PaperDraft
from rich.panel import Panel


class DocxGenerator(BaseAgent):
    """
    DOCX生成器：按照格式要求生成Word文档
    
    格式要求：
    - 正标题：4号宋体字
    - 副标题：宋体5号字
    - 摘要：300字以内，小4号仿宋体
    - 关键词：3-5个，分号隔开，小4号仿宋体
    - 正文：5号宋体，单倍行距，字数2500-10000
    - 脚注：宋体小5号
    - 参考文献：宋体小5号，放文末
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="DocxGenerator", **kwargs)
    
    def generate(
        self,
        draft: PaperDraft,
        output_path: str,
        author_name: Optional[str] = None,
        student_id: Optional[str] = None,
    ) -> str:
        """Generate DOCX file from paper draft."""
        self.log(f"生成DOCX文档: {output_path}", style="cyan")
        
        doc = Document()
        
        # Set default font for the document
        self._set_default_font(doc, "宋体")
        
        # 1. 标题 (4号宋体，居中)
        self._add_title(doc, draft.title)
        
        # 2. 副标题 (5号宋体，如果有)
        if draft.subtitle:
            self._add_subtitle(doc, draft.subtitle)
        
        # 3. 空行
        doc.add_paragraph()
        
        # 4. 作者信息（如果有）
        if author_name:
            self._add_author_info(doc, author_name, student_id)
            doc.add_paragraph()
        
        # 5. 摘要 (小4号仿宋体)
        self._add_abstract(doc, draft.abstract)
        
        # 6. 关键词 (小4号仿宋体)
        self._add_keywords(doc, draft.keywords)
        
        # 7. 空行分隔
        doc.add_paragraph()
        doc.add_paragraph()
        
        # 8. 引言/起语段落 (5号宋体)
        self._add_introduction(doc, draft.introduction)
        
        # 9. 正文各章节 (5号宋体，单倍行距)
        footnote_counter = 0
        for section in draft.sections:
            footnote_counter = self._add_section(
                doc, section, footnote_counter, draft.footnotes
            )
        
        # 10. 结论 (5号宋体)
        self._add_conclusion(doc, draft.conclusion)
        
        # 11. 参考文献 (宋体小5号)
        if draft.references:
            doc.add_paragraph()
            doc.add_paragraph()
            self._add_references(doc, draft.references)
        
        # Save document
        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        doc.save(output_path)
        
        self.log(f"文档已保存: {output_path}", style="green")
        
        return output_path
    
    def _set_default_font(self, doc: Document, font_name: str):
        """Set default font for the document."""
        style = doc.styles['Normal']
        font = style.font
        font.name = font_name
        font.size = Pt(10.5)  # 5号字体约10.5pt
        
        # Set Chinese font
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), font_name)
        style.element.rPr.append(rFonts)
    
    def _set_run_font(self, run, font_name: str, font_size: Pt, bold: bool = False):
        """Set font for a run."""
        run.font.name = font_name
        run.font.size = font_size
        run.font.bold = bold
        
        # Set Chinese font
        r = run._element
        rPr = r.get_or_add_rPr()
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), font_name)
        rPr.insert(0, rFonts)
    
    def _add_title(self, doc: Document, title: str):
        """Add main title (4号宋体，居中)."""
        # 4号字体 = 14pt
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(title)
        self._set_run_font(run, "宋体", Pt(14), bold=False)
    
    def _add_subtitle(self, doc: Document, subtitle: str):
        """Add subtitle (5号宋体，居中)."""
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(subtitle)
        self._set_run_font(run, "宋体", Pt(10.5), bold=False)
    
    def _add_author_info(
        self,
        doc: Document,
        author_name: str,
        student_id: Optional[str] = None,
    ):
        """Add author information."""
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        info = author_name
        if student_id:
            info += f"  ({student_id})"
        run = paragraph.add_run(info)
        self._set_run_font(run, "宋体", Pt(10.5))
    
    def _add_abstract(self, doc: Document, abstract: str):
        """Add abstract (小4号仿宋体)."""
        # 小4号 = 12pt
        paragraph = doc.add_paragraph()
        
        # "摘要："标签
        label_run = paragraph.add_run("摘要：")
        self._set_run_font(label_run, "仿宋", Pt(12), bold=True)
        
        # 摘要内容
        content_run = paragraph.add_run(abstract)
        self._set_run_font(content_run, "仿宋", Pt(12))
        
        # 左对齐
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    def _add_keywords(self, doc: Document, keywords: List[str]):
        """Add keywords (小4号仿宋体)."""
        paragraph = doc.add_paragraph()
        
        # "关键词："标签
        label_run = paragraph.add_run("关键词：")
        self._set_run_font(label_run, "仿宋", Pt(12), bold=True)
        
        # 关键词内容，用分号隔开
        keywords_text = "; ".join(keywords)
        content_run = paragraph.add_run(keywords_text)
        self._set_run_font(content_run, "仿宋", Pt(12))
    
    def _add_introduction(self, doc: Document, introduction: str):
        """Add introduction paragraph (5号宋体)."""
        paragraph = doc.add_paragraph(introduction)
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        paragraph.paragraph_format.first_line_indent = Cm(0.74)  # 首行缩进2字符
        
        for run in paragraph.runs:
            self._set_run_font(run, "宋体", Pt(10.5))
    
    def _add_section(
        self,
        doc: Document,
        section: dict,
        footnote_counter: int,
        footnotes: List[str],
    ) -> int:
        """Add a section with title and content."""
        # Section title (5号宋体，加粗)
        title_para = doc.add_paragraph()
        title_run = title_para.add_run(section["title"])
        self._set_run_font(title_run, "宋体", Pt(10.5), bold=True)
        title_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        
        # Section content (5号宋体)
        content = section["content"]
        
        # Split content into paragraphs
        paragraphs = content.split('\n')
        for para_text in paragraphs:
            if para_text.strip():
                para = doc.add_paragraph(para_text.strip())
                para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                para.paragraph_format.first_line_indent = Cm(0.74)
                
                for run in para.runs:
                    self._set_run_font(run, "宋体", Pt(10.5))
        
        return footnote_counter
    
    def _add_conclusion(self, doc: Document, conclusion: str):
        """Add conclusion section."""
        # 结论标题
        title_para = doc.add_paragraph()
        title_run = title_para.add_run("结语")
        self._set_run_font(title_run, "宋体", Pt(10.5), bold=True)
        title_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        
        # 结论内容
        para = doc.add_paragraph(conclusion)
        para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        para.paragraph_format.first_line_indent = Cm(0.74)
        
        for run in para.runs:
            self._set_run_font(run, "宋体", Pt(10.5))
    
    def _add_references(self, doc: Document, references: List[str]):
        """Add references section (小5号宋体)."""
        # 小5号 = 9pt
        # 标题
        title_para = doc.add_paragraph()
        title_run = title_para.add_run("参考文献")
        self._set_run_font(title_run, "宋体", Pt(9), bold=True)
        
        # 参考文献列表
        for ref in references:
            para = doc.add_paragraph(ref)
            para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            
            for run in para.runs:
                self._set_run_font(run, "宋体", Pt(9))


def generate_docx(
    draft: PaperDraft,
    output_path: str,
    author_name: Optional[str] = None,
    student_id: Optional[str] = None,
) -> str:
    """Convenience function to generate DOCX."""
    generator = DocxGenerator()
    return generator.generate(draft, output_path, author_name, student_id)
