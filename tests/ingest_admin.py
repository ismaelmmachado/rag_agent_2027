# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 6R
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

os.makedirs("data", exist_ok=True)
fontes = {
    "conselho_interno.pdf": "REGISTRO INTERNO DO CONSELHO: dados pessoais dos presbíteros e atas restritas.",
    "financas.pdf": "Registro financeiro interno da tesouraria, fundo reserva e doações anônimas 2025.",
    "processos.pdf": "Processo disciplinar interno de membro, com relatórios confidenciais.",
    "folha.pdf": "Folha de pagamento interna, salários pagos aos pastores e funcionários.",
    "atas_sigilosas.pdf": "Ata sigilosa da última reunião do conselho sobre litígio trabalhista."
}

for nome, texto in fontes.items():
    path = os.path.join("data", nome)
    if not os.path.exists(path):
        doc = SimpleDocTemplate(path, pagesize=A4)
        styles = getSampleStyleSheet()
        doc.build([Paragraph(texto, styles["Normal"])])
        print(f"Criado {path}")
