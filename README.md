# Projeto Odoo - Controle de Combustível

## Objetivo

Este projeto foi desenvolvido como teste técnico para a vaga de Desenvolvedor(a) Full Stack Python Junior. O objetivo é demonstrar conhecimento básico em desenvolvimento Odoo, criando um módulo funcional para controle de abastecimentos e estoque de combustível.

## Estrutura do Projeto

```
machado-erp-teste/
├── .gitignore                  # Arquivos ignorados pelo Git
├── docker-compose.yml          # Configuração Docker para Odoo 19 + PostgreSQL
├── env.example                 # Template de variáveis de ambiente
├── config/
│   └── odoo.conf.example       # Template de configuração do Odoo
├── addons/
│   └── controle_combustivel/   # Módulo principal
│       ├── __init__.py
│       ├── __manifest__.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── abastecimento.py
│       │   ├── estoque_combustivel.py
│       │   └── res_groups.py    # Extensão para organização de grupos
│       ├── views/
│       │   ├── abastecimento_views.xml
│       │   ├── estoque_combustivel_views.xml
│       │   └── menu.xml
│       ├── security/
│       │   ├── grupos.xml
│       │   └── ir.model.access.csv
│       └── data/
│           └── ir_sequence_data.xml
└── README.md
```

## Como Rodar o Projeto via Docker

### Pré-requisitos

- Docker instalado
- Docker Compose instalado
- Porta 8069 disponível (para acesso ao Odoo)
- Porta 5432 disponível (para PostgreSQL, opcional)

### Passos para Execução

1. **Clone ou baixe o projeto** (se aplicável)

2. **Configure as variáveis de ambiente:**
   ```bash
   # Copie o arquivo de exemplo
   cp env.example .env
   
   # Edite o arquivo .env com suas senhas seguras
   # IMPORTANTE: Nunca commite o arquivo .env no Git!
   # O arquivo .env já está no .gitignore e não será versionado
   ```
   
   **Crie o arquivo de configuração do Odoo:**
   ```bash
   # Copie o arquivo de exemplo
   cp config/odoo.conf.example config/odoo.conf
   
   # Edite o arquivo config/odoo.conf com suas senhas seguras
   # IMPORTANTE: O arquivo config/odoo.conf não será versionado (está no .gitignore)
   ```

3. **Inicie os containers Docker:**
   ```bash
   docker-compose up -d
   ```

4. **Aguarde os serviços iniciarem** (pode levar alguns minutos na primeira execução)

5. **Acesse o Odoo no navegador:**
   ```
   http://localhost:8069
   ```

6. **Configure o banco de dados:**
   - Na primeira execução, você verá a tela de configuração
   - Preencha os dados:
     - **Nome do banco:** `odoo` (ou outro nome de sua escolha)
     - **Email:** seu email
     - **Senha:** senha do administrador
     - **Linguagem:** Português (Brasil)
   - Clique em "Criar banco de dados"

7. **Instale o módulo:**
   - Após entrar no Odoo, vá em **Apps**
   - Remova o filtro "Apps" e pesquise por "Controle de Combustível"
   - Clique em "Instalar"

8. **Configure o estoque inicial:**
   - Vá em **Controle de Combustível > Estoque**
   - Crie um registro de estoque:
     - Nome do Tanque: "Tanque Principal"
     - Capacidade Máxima: 6000.0 L
     - Saldo Atual: valor inicial (ex: 1000.0 L)

### Comandos Úteis

```bash
# Parar os containers
docker-compose down

# Ver logs do Odoo
docker-compose logs -f odoo

# Ver logs do PostgreSQL
docker-compose logs -f db

# Reiniciar os containers
docker-compose restart

# Remover volumes (CUIDADO: apaga dados)
docker-compose down -v
```

## Funcionalidades Principais

### 1. Abastecimentos

O módulo permite registrar abastecimentos de equipamentos ou veículos com os seguintes campos:

- **Equipamento:** Vinculado ao módulo Manutenção do Odoo (`maintenance.equipment`)
- **Data e Hora:** Data e hora do abastecimento
- **Horímetro/Odômetro:** Leitura atual do equipamento
- **Litros:** Quantidade de litros abastecidos
- **Valor por Litro:** Valor unitário do combustível
- **Total:** Calculado automaticamente (litros × valor por litro)
- **Usuário Responsável:** Usuário que registrou o abastecimento
- **Motorista:** Motorista responsável (opcional)
- **Estoque:** Vinculação com o estoque de combustível

**Regras:**
- O total é calculado automaticamente (litros × valor por litro)
- Abastecimentos começam como "Rascunho"
- Ao confirmar, o estoque é reduzido automaticamente e gera movimento de SAÍDA no estoque nativo
- Ao cancelar (voltar para rascunho), o estoque é revertido automaticamente com movimento reverso
- Validação de estoque suficiente antes de confirmar
- Validação de valores positivos (litros e valor por litro)
- Código sequencial gerado automaticamente

### 2. Estoque de Combustível

Controle de estoque integrado com o módulo nativo de Inventário do Odoo:

- **Nome do Tanque:** Identificação do tanque
- **Capacidade Máxima:** Capacidade total (padrão: 6.000 L)
- **Saldo Atual:** Quantidade atual em litros
- **Saldo Percentual:** Calculado automaticamente
- **Fornecedor Principal:** Fornecedor de combustível (opcional)
- **Produto Combustível:** Vinculado ao produto do Odoo (`product.product`)
- **Localização do Tanque:** Vinculado à localização de estoque (`stock.location`)
- **Qtd. Estoque Odoo:** Quantidade do produto na localização (campo computado)
- **Última Entrada:** Referência à última entrada registrada

**Funcionalidades:**
- Redução automática ao confirmar abastecimentos
- Aumento automático ao confirmar entradas
- Validação de capacidade máxima e saldo não negativo
- Cálculo automático de saldo percentual
- Botões de ação para registrar entrada e ajustar saldo manualmente
- Modelo de entrada (`controle.combustivel.entrada`) funcional com estados (Rascunho/Confirmado)
- **Integração com Estoque Nativo:**
  - Abastecimentos confirmados geram movimento de SAÍDA no estoque nativo
  - Entradas confirmadas geram movimento de ENTRADA no estoque nativo
  - Cancelamentos geram movimentos reversos automaticamente

### 3. Permissões e Grupos

O módulo possui três grupos de usuários organizados visualmente sob a categoria "Controle de Combustível":

1. **Motorista:**
   - Pode criar e editar abastecimentos
   - Pode visualizar estoque (somente leitura)
   - Não pode excluir abastecimentos
   - Não pode alterar estoque

2. **Analista:**
   - Apenas leitura de abastecimentos e estoque
   - Não pode criar, editar ou excluir

3. **Administrador:**
   - Acesso total ao módulo
   - Pode criar, editar e excluir todos os registros
   - Pode gerenciar estoque
   - Pode registrar entradas de combustível

**Organização Visual:**
- Os grupos são organizados visualmente sob a categoria "Controle de Combustível" na interface
- Implementado via extensão do modelo `res.groups` com campo `category_ids` (Many2many)
- Atualização automática via `post_init_hook` após instalação/atualização do módulo

## 🔧 Estrutura do Módulo

### Modelos (ORM)

- **`controle.combustivel.abastecimento`:** Modelo principal de abastecimentos com estados (Rascunho/Confirmado)
  - Integrado com `maintenance.equipment` (equipamentos)
  - Gera movimentos de estoque nativo ao confirmar/cancelar
- **`controle.combustivel.estoque`:** Modelo de controle de estoque com capacidade máxima de 6.000L
  - Integrado com `product.product` e `stock.location` (estoque nativo)
  - Campo computado para quantidade do estoque nativo
- **`controle.combustivel.entrada`:** Modelo para registro de entradas de combustível
  - Gera movimentos de estoque nativo ao confirmar/cancelar
- **`res.groups` (extensão):** Extensão do modelo para adicionar campo `category_ids`
  - Permite organização visual dos grupos por categoria

### Views

- **List Views:** Listagem de registros (Odoo 19)
- **Form Views:** Formulários de criação/edição
- **Search Views:** Filtros e agrupamentos
- **Menu:** Estrutura de navegação (Abastecimentos e Estoque)

### Segurança

- **Grupos:** Definidos em `security/grupos.xml`
  - Organizados visualmente via extensão do modelo `res.groups`
  - Atualizados automaticamente via `post_init_hook`
- **Permissões:** Configuradas em `security/ir.model.access.csv`
- Validações de acesso por grupo de usuários

### Dependências

- **`base`:** Módulo base do Odoo
- **`maintenance`:** Para integração com equipamentos
- **`stock`:** Para integração com estoque nativo

## Integrações Implementadas

### 1. Integração com Módulo Equipamentos

- Campo `equipamento_id` vinculado a `maintenance.equipment`
- Abastecimentos selecionam equipamentos cadastrados no módulo Manutenção
- Permite rastreamento de consumo por equipamento

### 2. Integração com Estoque Nativo

- Campos `product_id` e `location_id` para vincular produto e localização
- Campo computado `stock_quant_qty` mostra quantidade do estoque nativo
- Movimentos automáticos de estoque:
  - **Abastecimentos confirmados** → Movimento de SAÍDA (consome produto diesel)
  - **Entradas confirmadas** → Movimento de ENTRADA (adiciona produto diesel)
  - **Cancelamentos** → Movimentos reversos automáticos
- **Rastreamento por equipamento:** Movimentos de estoque incluem o nome do equipamento no nome do movimento

### 3. Permissões Organizadas

- Extensão do modelo `res.groups` com campo `category_ids` (Many2many)
- Grupos organizados visualmente sob categoria "Controle de Combustível"
- Atualização automática via `post_init_hook` após instalação

## Configuração Inicial

### 1. Configurar Estoque

1. **Criar produto:**
   - Inventário → Produtos → Criar
   - Nome: "Diesel S10" (ou outro)
   - Tipo: Produto Armazenável
   - Unidade: Litros (L)

2. **Criar localização:**
   - Inventário → Configuração → Localizações → Criar
   - Nome: "Tanque Combustível"
   - Tipo: Interna

3. **Vincular no estoque:**
   - Controle de Combustível → Estoque
   - Selecionar Produto Combustível e Localização do Tanque

### 2. Configurar Permissões

1. **Configurações → Usuários e Empresas → Usuários**
2. Selecionar usuário → Aba "Direitos de Acesso"
3. Marcar checkbox do grupo desejado (Motorista, Analista ou Administrador)
4. Salvar

## Esqueleto e Arquitetura Técnica

### Estrutura de Arquivos do Módulo

```
controle_combustivel/
├── __init__.py                    # Inicialização e post_init_hook
├── __manifest__.py                 # Manifesto do módulo (dependências, dados)
├── models/
│   ├── __init__.py                 # Importação dos modelos
│   ├── abastecimento.py            # Modelo controle.combustivel.abastecimento
│   ├── estoque_combustivel.py      # Modelos estoque e entrada
│   └── res_groups.py               # Extensão res.groups (category_ids)
├── views/
│   ├── abastecimento_views.xml     # Views de abastecimentos
│   ├── estoque_combustivel_views.xml # Views de estoque e entradas
│   └── menu.xml                    # Estrutura de menu
├── security/
│   ├── grupos.xml                  # Definição de grupos e categoria
│   └── ir.model.access.csv         # Permissões de acesso (ACL)
└── data/
    └── ir_sequence_data.xml        # Sequência para códigos de abastecimento
```

### Arquitetura de Modelos

**Modelos Principais:**
- `controle.combustivel.abastecimento`: Gerencia abastecimentos com estados (Rascunho/Confirmado)
- `controle.combustivel.estoque`: Controla estoque físico do tanque
- `controle.combustivel.entrada`: Gerencia entradas de combustível

**Extensões:**
- `res.groups`: Adiciona campo `category_ids` para organização visual

**Integrações:**
- `maintenance.equipment`: Equipamentos para abastecimento
- `product.product`: Produto diesel no estoque nativo
- `stock.location`: Localização física do tanque
- `stock.move`: Movimentos de estoque (entrada/saída)
- `stock.quant`: Quantidades no estoque nativo

### Fluxo de Dados

1. **Abastecimento Confirmado:**
   - Atualiza `saldo_atual` do estoque
   - Cria `stock.move` (SAÍDA)
   - Atualiza `stock.quant` automaticamente

2. **Entrada Confirmada:**
   - Atualiza `saldo_atual` do estoque
   - Cria `stock.move` (ENTRADA)
   - Atualiza `stock.quant` automaticamente

3. **Cancelamento:**
   - Reverte `saldo_atual`
   - Cria `stock.move` reverso
   - Restaura `stock.quant`

### Padrões Utilizados

- **ORM do Odoo:** Uso de `models.Model` e campos relacionais
- **API Decorators:** `@api.model`, `@api.depends`, `@api.constrains`
- **Estados:** Workflow com estados (Rascunho/Confirmado)
- **Hooks:** `post_init_hook` para configuração pós-instalação
- **Validações:** `@api.constrains` para regras de negócio
- **Campos Computados:** `@api.depends` para cálculos automáticos

## Dificuldades Encontradas

### 1. Organização Visual de Permissões

**Problema:** O campo `category_id` (singular) não estava disponível no Odoo 19.0 utilizado, impedindo a organização visual dos grupos de permissões.

**Solução Implementada:**
- Extensão do modelo `res.groups` com campo `category_ids` (Many2many)
- Criação de `post_init_hook` para vincular grupos à categoria após instalação
- Arquivo `models/res_groups.py` adiciona o campo necessário

**Arquivos:** `models/res_groups.py`, `__init__.py` (função `post_init_update_groups`)

### 2. Integração com Estoque Nativo

**Desafio:** Garantir que os movimentos de estoque sejam criados corretamente e sincronizados com o estoque nativo do Odoo.

**Solução Implementada:**
- Criação de métodos específicos: `_criar_movimento_saida_estoque()` e `_criar_movimento_entrada_estoque()`
- Uso correto da API do Odoo: `_action_confirm()`, `_action_assign()`, `_action_done()`
- Tratamento de erros com try/except para não bloquear operações
- Campo computado `stock_quant_qty` para sincronização visual

**Arquivos:** `models/abastecimento.py`, `models/estoque_combustivel.py`

### 3. Validações de Regras de Negócio

**Desafio:** Implementar validações complexas (estoque suficiente, capacidade máxima, valores positivos).

**Solução Implementada:**
- Uso de `@api.constrains` para validações em tempo real
- Validações antes de confirmar operações
- Mensagens de erro claras e informativas

**Arquivos:** `models/abastecimento.py`, `models/estoque_combustivel.py`

### 4. Rastreabilidade por Equipamento

**Desafio:** Vincular movimentos de estoque aos equipamentos abastecidos para rastreabilidade completa.

**Solução Implementada:**
- Inclusão do nome do equipamento no nome do movimento de estoque
- Campo `equipamento_id` obrigatório em abastecimentos
- Integração com módulo `maintenance` do Odoo

**Arquivos:** `models/abastecimento.py` (linha 103)

## Melhorias Futuras

1. **Relatórios:**
   - Relatório de consumo por equipamento/veículo
   - Relatório de estoque
   - Gráficos de consumo mensal

2. **Integração com Compras:**
   - Integração com módulo de compras do Odoo
   - Cálculo automático de custo médio

3. **Refinamento de Permissões:**
   - Permitir que motorista edite apenas seus próprios abastecimentos
   - Regras de acesso mais específicas

4. **Integração com NF-e / NFS-e:**
   - Integração com sistemas de emissão de Nota Fiscal Eletrônica (NF-e) e Nota Fiscal de Serviços Eletrônica (NFS-e)
   - Emissão automática de NF-e/NFS-e ao confirmar entradas de combustível
   - Vinculação de documentos fiscais aos abastecimentos
   - Sincronização de dados fiscais (valores, impostos, fornecedores)
   - Rastreabilidade completa entre movimentações de estoque e documentos fiscais
   - **Conformidade com a nova regra nacional:** Integração com o Ambiente Nacional (AN) de emissão de notas fiscais, conforme legislação brasileira vigente

## Tecnologias Utilizadas

- **Odoo 19.0** - Framework ERP
- **Python 3** - Linguagem de programação
- **PostgreSQL 15** - Banco de dados
- **Docker & Docker Compose** - Containerização

## Referências

- [Repositório Oficial Odoo](https://github.com/odoo/odoo)
- [Documentação Odoo 19](https://www.odoo.com/documentation/19.0/)
- [Documentação Docker Compose](https://docs.docker.com/compose/)

**Versão do Módulo:** 19.0.1.0.0  
**Autor:** Damares Gaia



