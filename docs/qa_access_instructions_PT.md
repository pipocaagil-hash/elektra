# Instruções de Acesso para QA

## Visão Geral

Este documento fornece instruções passo a passo para a equipe de QA acessar a aplicação de mapeamento de rotas remotamente.

## Pré-requisitos

- Computador com navegador web (Chrome, Firefox, Safari, Edge)
- Conexão com a internet
- URL de acesso fornecida pelo desenvolvedor

## Opção 1: Acesso via ngrok (Recomendado)

### O que é ngrok?

ngrok é um serviço que cria um túnel seguro para acessar aplicações locais pela internet. Não requer configuração de firewall.

### Passo 1: Obter a URL de Acesso

O desenvolvedor executará:
```bash
python run_with_ngrok.py
```

Isso gerará uma URL pública como:
```
https://abc123def456.ngrok-free.app
```

### Passo 2: Acessar a Aplicação

1. Abra seu navegador web
2. Cole a URL fornecida na barra de endereços
3. Pressione Enter

### Passo 3: Aceitar Certificado (Se Necessário)

Se aparecer um aviso de certificado:
1. Clique em "Avançado" ou "Advanced"
2. Clique em "Prosseguir para o site" ou "Proceed to website"
3. A página carregará normalmente

### Passo 4: Fazer Login

Use as credenciais fornecidas:
- **Usuário:** admin
- **Senha:** password123

Ou:
- **Usuário:** user
- **Senha:** password123

## Opção 2: Acesso Local na Mesma Rede

Se estiver na mesma rede que o servidor:

### Passo 1: Obter o IP do Servidor

Peça ao desenvolvedor para executar:
```bash
python src/core/web_main.py
```

O IP será exibido como:
```
Remote: http://192.168.3.31:5000
```

### Passo 2: Acessar a Aplicação

1. Abra seu navegador
2. Digite o IP na barra de endereços: `http://192.168.3.31:5000`
3. Pressione Enter

### Passo 3: Fazer Login

Use as mesmas credenciais da Opção 1.

## Funcionalidades da Aplicação

### Mapa Interativo

- **Clique no Mapa:** Clique em qualquer lugar do mapa para selecionar seu ponto de partida
- **Marcadores de Pontos de Carregamento:** Mostram estações de carregamento com cores:
  - Verde: Disponível (Livre)
  - Vermelho: Ocupado
  - Laranja: Em manutenção
  - Cinza: Desativado

### Seleção de Rota

1. Clique no mapa para selecionar o ponto de partida
2. Selecione um destino no dropdown "Chegada"
3. Clique em "Calcular Rota"
4. A rota será exibida no mapa

### Informações de Pontos de Carregamento

1. Clique em um marcador no mapa
2. Uma janela popup aparecerá com:
   - Nome da estação
   - Tipo de conector
   - Potência disponível
   - Status de disponibilidade
3. Clique em "Selecionar como Partida" para usar como ponto de partida

### Alternar Idioma

1. Clique no ícone de globo (🌐) no canto superior direito
2. Selecione "Português" ou "English"

## Testes Recomendados

### Teste 1: Navegação Básica

1. Acesse a aplicação
2. Faça login com as credenciais fornecidas
3. Verifique se o mapa carrega corretamente
4. Verifique se os marcadores de pontos de carregamento aparecem

### Teste 2: Seleção de Ponto de Partida

1. Clique em diferentes pontos do mapa
2. Verifique se o ponto de partida é atualizado
3. Teste clicando em marcadores de pontos de carregamento
4. Verifique se o botão "Selecionar como Partida" funciona

### Teste 3: Cálculo de Rota

1. Selecione um ponto de partida
2. Selecione um destino no dropdown
3. Clique em "Calcular Rota"
4. Verifique se a rota é exibida no mapa
5. Verifique se as informações de rota aparecem abaixo do mapa

### Teste 4: Disponibilidade de Pontos

1. Clique em diferentes marcadores
2. Verifique se o status de disponibilidade está correto
3. Verifique se as cores dos marcadores correspondem ao status:
   - Verde para "Livre"
   - Vermelho para "Ocupado"
   - Laranja para "Em manutenção"
   - Cinza para "Desativado"

### Teste 5: Alternar Destinos

1. Clique no botão "Mostrar Destinos"
2. Verifique se os marcadores ficam mais visíveis
3. Clique novamente para "Ocultar Destinos"
4. Verifique se os marcadores ficam mais opacos

### Teste 6: Mudança de Idioma

1. Clique no seletor de idioma
2. Selecione "English"
3. Verifique se toda a interface muda para inglês
4. Selecione "Português" novamente
5. Verifique se a interface volta ao português

## Relatório de Bugs

Se encontrar algum problema:

1. **Anote o que aconteceu:** Descreva exatamente o que você estava fazendo
2. **Anote o resultado esperado:** O que deveria ter acontecido
3. **Anote o resultado real:** O que realmente aconteceu
4. **Tire uma captura de tela:** Se possível, capture a tela mostrando o problema
5. **Anote o navegador e versão:** Ex: Chrome 120.0
6. **Anote o horário:** Quando o problema ocorreu

Exemplo de relatório:
```
Título: Mapa não carrega ao fazer login

Passos para reproduzir:
1. Acesso a URL ngrok
2. Faço login com admin/password123
3. Clico em "Mapa"

Resultado esperado:
O mapa deve carregar com os marcadores de pontos de carregamento

Resultado real:
A página fica em branco e não carrega nada

Navegador: Chrome 120.0
Horário: 15/03/2026 14:30
```

## Troubleshooting

### Não consigo acessar a URL

- Verifique se tem conexão com a internet
- Verifique se a URL está correta
- Tente em outro navegador
- Peça ao desenvolvedor para verificar se o servidor está rodando

### O mapa não carrega

- Recarregue a página (F5 ou Ctrl+R)
- Limpe o cache do navegador
- Tente em outro navegador
- Verifique sua conexão com a internet

### Não consigo fazer login

- Verifique se está digitando as credenciais corretamente
- Verifique se o Caps Lock está desativado
- Tente criar uma nova conta clicando em "Registrar"

### Os marcadores não aparecem

- Recarregue a página
- Verifique se o arquivo CSV com os dados está correto
- Peça ao desenvolvedor para verificar os logs do servidor

### A rota não calcula

- Verifique se selecionou um ponto de partida (clicando no mapa)
- Verifique se selecionou um destino no dropdown
- Verifique se tem conexão com a internet (necessária para calcular rota)
- Tente novamente em alguns segundos

## Contato

Para dúvidas ou problemas, entre em contato com o desenvolvedor responsável.
