# Automação local com n8n e SQLite

[![testes](https://github.com/MarcusFernando/automacao-n8n-sqlite/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/MarcusFernando/automacao-n8n-sqlite/actions/workflows/testes.yml)

Demonstração com dados fictícios e avisos simulados; sem envio externo.

O workflow chama relay.py via Execute Command; há gatilho manual e consumidor agendado. Retry limitado, fila e idempotência são locais ao SQLite, não garantem exatamente-uma-vez externo. Antes do primeiro commit a entrada não é persistida: o emissor precisa conservar e reenviar o mesmo ID e conteúdo. Não houve teste de perda de energia, crash durante commit ou migração; use banco novo. Não use em produção.

## Teste local verificado

Requer Python 3; dentro deste diretório, execute:

    python3 -m unittest -v test_relay test_r2 test_integration_r2

Dados e bancos são temporários e sintéticos. A primeira execução falhou em um teste sensível a tempo e a segunda passou: veja os dois logs. Repetibilidade não está garantida. Este comando não executa o runtime n8n.

## Workflow n8n

workflow-exportado.json é um workflow para n8n 1.117.3; package-lock.json fixa as dependências. O runtime e a importação não foram reexecutados nesta entrega. A auditoria anterior documentou execução local, não é uma prova nova. Execute Command pode executar comandos no host; não importe ou rode em ambientes não confiáveis. Nada de conta, rede pública ou produção foi testado aqui. Make foi excluído.

## Variáveis de ambiente

Os 4 nós Execute Command do workflow leem duas variáveis, que precisam existir no ambiente do n8n antes de importar: AUTOMACAO_DIR (diretório onde está relay.py) e AUTOMACAO_DB (caminho do arquivo SQLite da fila). Sem elas, esses nós falham.

## Licenças

Código próprio: MIT em LICENSE. O n8n e suas dependências não estão incluídos e têm licenças próprias; consulte https://github.com/n8n-io/n8n/blob/n8n%401.117.3/LICENSE.md e https://docs.n8n.io/n8n-community-license/ . MIT do código próprio não altera essas condições. Não é parecer jurídico.
