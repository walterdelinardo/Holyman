# Arquitetura do Sistema Holy Man

## 1. Visão Geral

O sistema Holy Man será um ERP (Enterprise Resource Planning) abrangente, projetado para otimizar as operações internas da empresa, desde a gestão de estoque e produção até o financeiro, RH e vendas. Além disso, contará com integrações inteligentes para automação de comunicação via WhatsApp e processamento de pedidos com IA.

## 2. Módulos Principais

*   **Gestão de Estoque:** Controle de entrada e saída (quantidade/peso), alertas de estoque mínimo, histórico de movimentações.
*   **Pedidos de Produção:** Geração de ordens de produção, controle de status, baixa automática de matéria-prima e entrada de produto final.
*   **Financeiro:** Contas a pagar e receber, fluxo de caixa, controle de boletos, relatórios por período e centro de custo.
*   **Pagamentos de Funcionários:** Cadastro de colaboradores, cálculo de salários, adiantamentos, descontos, comprovantes e histórico.
*   **Faturamento e Vendas:** Emissão de pedidos de venda e notas fiscais (NF-e), cadastro de clientes, relatórios de vendas.
*   **Integração com WhatsApp e IA:** Atendente virtual, envio automático de boletos, atualizações de pedidos, lembretes de pagamento, confirmações de produção.

## 3. Tecnologias Sugeridas

*   **Backend:** Python com Flask/FastAPI (para consistência com a análise de dados e flexibilidade).
*   **Frontend:** React (conforme sugerido, para uma interface de usuário moderna e responsiva).
*   **Banco de Dados:** PostgreSQL (conforme sugerido, robusto e escalável).
*   **API Fiscal:** NFE.io (conforme sugerido).
*   **Integração WhatsApp:** WhatsApp Business API + N8N (para automação e gatilhos).
*   **OCR/NLP:** OpenAI GPT (para leitura de pedidos em PDF/WhatsApp).

## 4. Estrutura do Banco de Dados (Esboço)

Considerando os dados de produtos fornecidos e as funcionalidades, as tabelas iniciais incluirão:

*   **Produtos:**
    *   `id` (PK)
    *   `codigo` (VARCHAR, UNIQUE)
    *   `aplicacao` (TEXT)
    *   `preco` (DECIMAL)
    *   `unidade_medida` (VARCHAR, ex: 'peça', 'kg')
    *   `estoque_atual` (DECIMAL)
    *   `estoque_minimo` (DECIMAL)

*   **MovimentacoesEstoque:**
    *   `id` (PK)
    *   `produto_id` (FK para Produtos)
    *   `tipo_movimentacao` (VARCHAR, ex: 'entrada', 'saida', 'perda')
    *   `quantidade` (DECIMAL)
    *   `data_movimentacao` (TIMESTAMP)
    *   `origem_destino` (VARCHAR, ex: 'venda', 'compra', 'producao')

*   **PedidosProducao:**
    *   `id` (PK)
    *   `data_pedido` (DATE)
    *   `prazo_entrega` (DATE)
    *   `status` (VARCHAR, ex: 'Em produção', 'Concluído', 'Cancelado')
    *   `produto_final_id` (FK para Produtos)
    *   `quantidade_produzir` (DECIMAL)

*   **MateriaisProducao (Tabela de Junção para PedidosProducao e Produtos):**
    *   `pedido_producao_id` (FK para PedidosProducao)
    *   `materia_prima_id` (FK para Produtos)
    *   `quantidade_necessaria` (DECIMAL)

*   **Clientes:**
    *   `id` (PK)
    *   `nome` (VARCHAR)
    *   `contato` (VARCHAR)
    *   `condicoes_pagamento` (TEXT)

*   **Vendas:**
    *   `id` (PK)
    *   `cliente_id` (FK para Clientes)
    *   `data_venda` (TIMESTAMP)
    *   `valor_total` (DECIMAL)
    *   `status_pagamento` (VARCHAR)

*   **ItensVenda (Tabela de Junção para Vendas e Produtos):**
    *   `venda_id` (FK para Vendas)
    *   `produto_id` (FK para Produtos)
    *   `quantidade` (DECIMAL)
    *   `preco_unitario` (DECIMAL)

*   **ContasPagar:**
    *   `id` (PK)
    *   `descricao` (TEXT)
    *   `valor` (DECIMAL)
    *   `data_vencimento` (DATE)
    *   `status` (VARCHAR, ex: 'Pendente', 'Pago')
    *   `fornecedor` (VARCHAR)
    *   `centro_custo` (VARCHAR)

*   **ContasReceber:**
    *   `id` (PK)
    *   `descricao` (TEXT)
    *   `valor` (DECIMAL)
    *   `data_vencimento` (DATE)
    *   `status` (VARCHAR, ex: 'Pendente', 'Recebido')
    *   `cliente_id` (FK para Clientes)
    *   `centro_custo` (VARCHAR)

*   **Funcionarios:**
    *   `id` (PK)
    *   `nome` (VARCHAR)
    *   `salario` (DECIMAL)
    *   `cargo` (VARCHAR)

*   **PagamentosFuncionarios:**
    *   `id` (PK)
    *   `funcionario_id` (FK para Funcionarios)
    *   `data_pagamento` (DATE)
    *   `valor_bruto` (DECIMAL)
    *   `descontos` (DECIMAL)
    *   `valor_liquido` (DECIMAL)

## 5. Segurança e Acesso

*   **Autenticação e Autorização:** Implementação de JWT (JSON Web Tokens) para autenticação e controle de acesso baseado em papéis (RBAC) para diferentes níveis de usuário (administrador, financeiro, produção, vendas).
*   **Logs de Auditoria:** Registro detalhado de todas as ações dos usuários no sistema para rastreabilidade.
*   **Backup:** Configuração de backups diários automáticos do banco de dados.

## 6. Próximos Passos

1.  Configurar o ambiente de desenvolvimento (Python, Node.js, PostgreSQL).
2.  Criar o esquema do banco de dados no PostgreSQL.
3.  Desenvolver o backend com as APIs REST para cada módulo.
4.  Desenvolver o frontend com React, consumindo as APIs do backend.
5.  Importar os dados dos arquivos Excel para a tabela de Produtos.
6.  Implementar as integrações com WhatsApp, NFE.io e IA.
7.  Realizar testes completos e preparar para deploy.

