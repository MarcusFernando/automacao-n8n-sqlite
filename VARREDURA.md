# Varredura limitada de privacidade

Comando no diretório do projeto: `python3 varrer.py`. Resultado: 14 arquivos examinados, excluindo este relatório e o manifesto; segredos por padrões selecionados 0, e-mails 0, CPF formatado 0, telefone formatado 0, caminhos /home ou /root 0, nome específico do empregador 0. Os seis nós do workflow foram inspecionados: nenhum campo credentials preenchido; entrada demonstrada é fictícia.

Na cópia foram removidas 13 ocorrências de padrão de e-mail em mensagens informativas `deprecated` do lockfile, sem mudar URLs, versões ou integridade. O primeiro log teve caminhos internos redigidos. Make e recibos originais foram excluídos. Logs foram revisados antes de anexar.

Limites: expressões reconhecem apenas formatos selecionados, não todos os segredos, CPFs, telefones, nomes de pessoas ou variantes do empregador. Nomes não têm detector exaustivo; URLs e dependências têm metadados de terceiros. Não representa garantia de privacidade ou autorização de publicação. O scan não testa a funcionalidade do npm após a alteração documental do lockfile.
