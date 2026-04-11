# Acesso Remoto - Instruções

## Problema
Não consegue acessar o servidor de outro computador na rede.

## Solução Recomendada: Usar ngrok (Sem abrir Firewall)

### O que é ngrok?
ngrok cria um túnel seguro que expõe seu servidor local para a internet com uma URL pública temporária. Não precisa abrir portas no firewall!

### Passo 1: Instalar pyngrok

1. Abra PowerShell ou CMD
2. Execute:
```bash
pip install pyngrok
```

### Passo 2: Executar o Servidor com ngrok

1. Abra PowerShell/CMD na pasta do projeto
2. Execute:
```bash
python run_with_ngrok.py
```

### Passo 3: Copiar a URL Pública

Você verá algo como:
```
SUCCESS: ngrok tunnel created!

Public URL: https://abc123def456.ngrok.io
```

Copie a URL: `https://abc123def456.ngrok.io`

### Passo 4: Acessar de Outro Computador

Do outro computador, abra o navegador e acesse a URL do ngrok:
```
https://abc123def456.ngrok.io
```

### Credenciais Padrão

- **Usuário:** admin
- **Senha:** password123

Ou:
- **Usuário:** user
- **Senha:** password123

---

## Alternativa: Abrir Porta no Windows Firewall

Se preferir não usar ngrok, pode abrir a porta localmente:

### Opção A: Apenas para a rede local (Seguro)

```powershell
netsh advfirewall firewall add rule name="Flask App Port 5000" dir=in action=allow protocol=tcp localport=5000 remoteip=192.168.3.0/24
```

### Opção B: Para qualquer computador

```powershell
netsh advfirewall firewall add rule name="Flask App Port 5000" dir=in action=allow protocol=tcp localport=5000
```

Depois acesse: `http://192.168.3.31:5000`

---

## Comparação

| Método | Vantagens | Desvantagens |
|--------|-----------|-------------|
| **ngrok** | Sem firewall, URL pública, seguro | Requer internet, URL muda a cada execução |
| **Firewall Local** | Rápido, sem dependências | Precisa abrir porta, apenas rede local |
| **Firewall Global** | Simples | Expõe porta para internet, menos seguro |

---

## Troubleshooting

### ngrok não funciona?
1. Verifique se tem internet
2. Verifique se o servidor Flask está rodando em http://localhost:5000
3. Verifique se pyngrok está instalado: `pip install pyngrok`
4. Verifique se o token está correto em `data/credentials/ngrok_autotoken.py`

### Ainda não consegue conectar?
1. Verifique o IP correto: `ipconfig` (Windows)
2. Teste a conectividade: `ping 192.168.3.31`
3. Verifique se a porta está aberta: `telnet 192.168.3.31 5000`
