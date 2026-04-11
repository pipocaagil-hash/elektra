# Rodando Versões v1.0 e v2.0

Este projeto possui duas versões rodando em portas diferentes com ngrok:

## Versão 1.0 (Porta 5000)
**Recursos:**
- ✓ Mapeamento de rotas
- ✓ Seleção de pontos de carregamento
- ✓ Exibição de endereços
- ✓ URLs compartilháveis
- ✓ Tratamento de erros

**Como rodar:**
```bash
python run_v1_port_5000.py
```

**Acesso:**
- Local: http://localhost:5000
- Remoto: URL ngrok será exibida no console

---

## Versão 2.0 (Porta 5001)
**Recursos (v1.0 + novos):**
- ✓ Sistema de Feedback de Usuários
- ✓ Botão "Está Funcionando"
- ✓ Botão "Reportar Problema" com 6 tipos
- ✓ Banco de dados SQLite para feedback
- ✓ Contadores de confiabilidade

**Como rodar:**
```bash
python run_v2_port_5001.py
```

**Acesso:**
- Local: http://localhost:5001
- Remoto: URL ngrok será exibida no console

---

## Rodando Ambas Simultaneamente

**Terminal 1 - v1.0:**
```bash
python run_v1_port_5000.py
```

**Terminal 2 - v2.0:**
```bash
python run_v2_port_5001.py
```

Cada versão terá sua própria URL ngrok pública.

---

## Credenciais Padrão

Ambas as versões usam as mesmas credenciais:

**Usuário 1:**
- Username: `admin`
- Password: `password123`

**Usuário 2:**
- Username: `user`
- Password: `password123`

---

## Banco de Dados

**v1.0:** Não usa banco de dados (apenas CSV)

**v2.0:** Usa SQLite (`data/database/app.db`)
- Tabela `points` - Informações dos pontos
- Tabela `point_feedback` - Feedback dos usuários

O banco é criado automaticamente na primeira execução.

---

## Diferenças Principais

| Recurso | v1.0 | v2.0 |
|---------|------|------|
| Mapa interativo | ✓ | ✓ |
| Seleção de pontos | ✓ | ✓ |
| Endereços | ✓ | ✓ |
| URLs compartilháveis | ✓ | ✓ |
| Feedback de usuários | ✗ | ✓ |
| Botão "Funcionando" | ✗ | ✓ |
| Botão "Problema" | ✗ | ✓ |
| Banco de dados | ✗ | ✓ |
| Contadores | ✗ | ✓ |

---

## Testando as Novas Features (v2.0)

1. Acesse http://localhost:5001
2. Faça login com as credenciais padrão
3. Clique em um marcador no mapa
4. No popup, você verá:
   - Botão "Selecionar como Partida" (azul)
   - Botão "✓ Funcionando" (verde)
   - Botão "⚠ Problema" (vermelho)

5. **Teste "Está Funcionando":**
   - Clique no botão verde
   - Mensagem de sucesso aparecerá
   - Feedback é registrado no banco

6. **Teste "Reportar Problema":**
   - Clique no botão vermelho
   - Modal abre com 6 opções
   - Selecione uma opção
   - Clique em "Confirmar"
   - Mensagem de sucesso aparecerá
   - Feedback é registrado no banco

---

## Troubleshooting

**Erro: pyngrok not installed**
```bash
pip install pyngrok
```

**Erro: ngrok_autotoken not found**
1. Crie o arquivo: `data/credentials/ngrok_autotoken.py`
2. Adicione: `ngrok_autotoken='YOUR_TOKEN_HERE'`
3. Obtenha seu token em: https://dashboard.ngrok.com/get-started/your-authtoken

**Erro: Porta já em uso**
- v1.0 usa porta 5000
- v2.0 usa porta 5001
- Se uma porta estiver em uso, encerre o processo ou use outra porta

**Banco de dados corrompido**
- Delete `data/database/app.db`
- Será recriado automaticamente na próxima execução

---

## Notas

- Ambas as versões compartilham o mesmo código Flask
- A diferença está em `src/templates/map_view.html` (UI) e `src/core/web_server.py` (endpoint)
- O banco SQLite é criado em `data/app.db`
- Logs são exibidos no console de cada terminal
