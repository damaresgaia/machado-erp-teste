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
│       │   └── estoque_combustivel.py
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

- **Equipamento/Placa:** Identificação do equipamento ou placa do veículo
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
- Ao confirmar, o estoque é reduzido automaticamente
- Ao cancelar (voltar para rascunho), o estoque é revertido automaticamente
- Validação de estoque suficiente antes de confirmar
- Validação de valores positivos (litros e valor por litro)
- Código sequencial gerado automaticamente

### 2. Estoque de Combustível

Controle simples de estoque com:

- **Nome do Tanque:** Identificação do tanque
- **Capacidade Máxima:** Capacidade total (padrão: 6.000 L)
- **Saldo Atual:** Quantidade atual em litros
- **Saldo Percentual:** Calculado automaticamente
- **Fornecedor Principal:** Fornecedor de combustível (opcional)
- **Última Entrada:** Referência à última entrada registrada

**Funcionalidades:**
- Redução automática ao confirmar abastecimentos
- Aumento automático ao confirmar entradas
- Validação de capacidade máxima e saldo não negativo
- Cálculo automático de saldo percentual
- Botões de ação para registrar entrada e ajustar saldo manualmente
- Modelo de entrada (`controle.combustivel.entrada`) funcional com estados (Rascunho/Confirmado)

### 3. Permissões e Grupos

O módulo possui três grupos de usuários:

1. **Motorista:**
   - Pode criar e editar abastecimentos
   - Pode visualizar estoque (somente leitura)
   - Não pode excluir abastecimentos

2. **Analista:**
   - Apenas leitura de abastecimentos e estoque
   - Não pode criar, editar ou excluir

3. **Administrador de Combustível:**
   - Acesso total ao módulo
   - Pode criar, editar e excluir todos os registros
   - Pode gerenciar estoque
   - Pode registrar entradas de combustível

## 🔧 Estrutura do Módulo

### Modelos (ORM)

- **`controle.combustivel.abastecimento`:** Modelo principal de abastecimentos com estados (Rascunho/Confirmado)
- **`controle.combustivel.estoque`:** Modelo de controle de estoque com capacidade máxima de 6.000L
- **`controle.combustivel.entrada`:** Modelo para registro de entradas de combustível (aumenta estoque ao confirmar)

### Views

- **List Views:** Listagem de registros (Odoo 19)
- **Form Views:** Formulários de criação/edição
- **Search Views:** Filtros e agrupamentos
- **Menu:** Estrutura de navegação (Abastecimentos e Estoque)

### Segurança

- **Grupos:** Definidos em `security/grupos.xml`
- **Permissões:** Configuradas em `security/ir.model.access.csv`
- Validações de acesso por grupo de usuários

## Dificuldades Encontradas

Como este foi meu primeiro contato com desenvolvimento Odoo, encontrei alguns desafios durante o aprendizado:

1. **Aprendizado da Estrutura do Odoo:**
   - Entender a arquitetura MVC do Odoo (Models, Views, Controllers)
   - Compreender o sistema de módulos e manifestos
   - Aprender a sintaxe XML para views e a estrutura de segurança

2. **Validação de Estoque:**
   - Entender como garantir que o estoque não fique negativo
   - Implementar validação de capacidade máxima
   - Aprender a usar `@api.constrains` para validações automáticas

3. **Sistema de Permissões:**
   - Compreender como funcionam os grupos de usuários no Odoo
   - Aprender a configurar permissões através de `ir.model.access.csv`

## Melhorias Futuras

1. **Refinamento de Permissões:**
   - Melhorar a granularidade das permissões (ex: permitir que motorista edite apenas seus próprios abastecimentos)
   - Implementar regras de acesso mais específicas conforme necessário

2. **Integração com Compras:**
   - Implementar wizard completo para registro de entradas
   - Integração com módulo de compras do Odoo
   - Cálculo automático de custo médio

3. **Relatórios:**
   - Relatório de consumo por equipamento/veículo
   - Relatório de estoque
   - Gráficos de consumo mensal

## Proposta de Integração com NF-e / NFS-e

### Estrutura Proposta

1. **Modelo de Nota Fiscal:**
   ```python
   class NotaFiscal(models.Model):
       _name = 'controle.combustivel.nota.fiscal'
       # Campos: número, série, chave de acesso, XML, etc.
   ```
2. **Integração com Entrada:**
   - Vincular entrada de combustível com nota fiscal
   - Importar dados da NF-e (litros, valor, fornecedor)
   - Validar dados importados

3. **Fluxo Proposto:**
   ```
   NF-e Recebida → Importar XML → Validar Dados → 
   Criar Entrada → Atualizar Estoque → Vincular NF-e
   ```
4. **Campos Adicionais:**
   - Chave de acesso da NF-e
   - XML da nota fiscal
   - Status de validação
   - Data de emissão e recebimento

5. **Funcionalidades:**
   - Importação manual de XML
   - Validação automática de dados
   - Consulta de status na SEFAZ
   - Geração de relatórios fiscais

### Exemplo de Estrutura

```python
class EntradaCombustivel(models.Model):
    _inherit = 'controle.combustivel.entrada'
    
    nota_fiscal_id = fields.Many2one('controle.combustivel.nota.fiscal')
    chave_acesso = fields.Char('Chave de Acesso')
    xml_nfe = fields.Binary('XML da NF-e')
    status_validacao = fields.Selection([
        ('pendente', 'Pendente'),
        ('validado', 'Validado'),
        ('erro', 'Erro'),
    ])
```

## Referências Utilizadas

- [Repositório Oficial Odoo](https://github.com/odoo/odoo)
- [Documentação Odoo 19 (PT-BR)](https://www.odoo.com/documentation/19.0/pt_BR/applications/general.html)
- [Documentação Docker Compose](https://docs.docker.com/compose/)

**Versão do Módulo:** 19.0.1.0.0


