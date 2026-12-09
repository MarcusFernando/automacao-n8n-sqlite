"""Contagens heurísticas, sem imprimir valores; não substitui revisão humana."""
from pathlib import Path
import re

PATTERNS = {
    'segredos': r'(?i)(?:sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)',
    'email': r'(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b',
    'cpf': r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',
    'telefone': r'(?<!\d)\(?\d{2}\)?[ -]9?\d{4}[ -]\d{4}(?!\d)',
    'caminho_interno': r'/(?:home|root)/[^\s"\']+',
    'empregador': r'(?i)brasil' + r'hosp',
}
files = sorted(p for p in Path('.').rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts and p.name not in ('VARREDURA.md', 'SHA256SUMS'))
print('arquivos examinados:', len(files))
for name, pattern in PATTERNS.items():
    print(name + ':', sum(len(re.findall(pattern, p.read_text(errors='replace'))) for p in files))
