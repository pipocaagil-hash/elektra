# Fluxo Online — App Android + Flask + ngrok

## Resposta curta

Não precisa de projeto separado. O backend Flask já existe em
`d:\POC_PipocaAgil\elektra` e o script `run_with_ngrok.py` já está pronto.
Você roda tudo no mesmo PC.

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                        SEU PC (Windows)                         │
│                                                                 │
│   ┌─────────────────────┐        ┌────────────────────────┐    │
│   │  Flask Backend      │        │  ngrok agent           │    │
│   │  d:\POC_PipocaAgil\ │◄──────►│  (processo local)      │    │
│   │  elektra\           │  HTTP  │                        │    │
│   │  porta 5001         │        │  porta 5001 → túnel    │    │
│   └─────────────────────┘        └───────────┬────────────┘    │
│           │ SQLite DB                         │                 │
│           │ data/app.db                       │ HTTPS túnel     │
└───────────┼───────────────────────────────────┼─────────────────┘
            │                                   │
            │                          ┌────────▼──────────────┐
            │                          │  ngrok cloud          │
            │                          │  https://xxxx.ngrok.io│
            │                          └────────┬──────────────┘
            │                                   │
            │                          ┌────────▼──────────────┐
            │                          │  Android App          │
            │                          │  Retrofit → HTTPS     │
            │                          │  API_BASE_URL =       │
            │                          │  https://xxxx.ngrok.io│
            └──────────────────────────┘
```

---

## Componentes

| Componente | Local | Função |
|-----------|-------|--------|
| Flask backend | `d:\POC_PipocaAgil\elektra\src\` | API REST — login, pontos, feedback, check-ins |
| SQLite database | `d:\POC_PipocaAgil\elektra\data\app.db` | Armazena todos os dados |
| ngrok agent | processo local no seu PC | Cria um túnel HTTPS público apontando para Flask |
| Android App | `C:\Users\Rodrigo\AndroidStudioProjects\Elektra` | Consome a API via Retrofit |

---

## Fluxo de uma requisição

```
1. App Android faz: GET https://abc123.ngrok.io/api/charging_points
        │
2. ngrok cloud recebe e repassa para o agente no seu PC
        │
3. ngrok agent encaminha para: http://localhost:5001/api/charging_points
        │
4. Flask processa, consulta SQLite, retorna JSON
        │
5. ngrok devolve a resposta ao app Android
        │
6. Retrofit deserializa o JSON → ChargingPointDto → tela
```

---

## Domínio Estático ngrok (static domain)

| Campo | Valor |
|-------|-------|
| **Domain** | `yuriko-nardine-intercolonially.ngrok-free.dev` |
| **ID** | `rd_3AzDmqSDBDRo9feiAWzr0cFt1QN` |
| **Description** | `elektra-pipoca.ngrok-free.app` |
| **Created** | Mar 15, 2026 11:57 AM |
| **Status** | 0 Endpoints (adicionar endpoint ao iniciar) |

> "This dev domain is yours forever. Matching public endpoints don't accrue endpoint hours."

### Configurar no projeto

Em `data/credentials/ngrok_autotoken.py` (arquivo real, não o mock):
```python
ngrok_autotoken = 'seu_token_aqui'
ngrok_static_domain = 'yuriko-nardine-intercolonially.ngrok-free.dev'
```

### Configurar no app Android

Em `local.properties`:
```
NGROK_URL=https://yuriko-nardine-intercolonially.ngrok-free.dev
```

Em `app/build.gradle.kts` debug block:
```kotlin
val ngrokUrl = project.findProperty("NGROK_URL") as String? ?: "http://10.0.2.2:5001"
buildConfigField("String", "API_BASE_URL", "\"$ngrokUrl\"")
```

### Pré-requisitos

1. Conta no ngrok: https://dashboard.ngrok.com (grátis)
2. Token em: https://dashboard.ngrok.com/get-started/your-authtoken
3. **Domínio estático (recomendado):** https://dashboard.ngrok.com/domains → "New Domain" → copie o domínio gerado (ex: `elektra-pipoca.ngrok-free.app`)
4. Credenciais salvas em `data/credentials/ngrok_autotoken.py`:
   ```python
   ngrok_autotoken = 'seu_token_aqui'
   ngrok_static_domain = 'elektra-pipoca.ngrok-free.app'  # ou None para URL aleatória
   ```

### Passo a passo

**1. Iniciar o backend com ngrok (no seu PC):**
```
cd d:\POC_PipocaAgil\elektra
venv\Scripts\python.exe run_with_ngrok.py
```

A URL pública aparece no terminal, ex:
```
Public URL: https://abc123.ngrok-free.app
```

**2. Atualizar a URL no app Android:**

O app usa `BuildConfig.API_BASE_URL`. Para o build de release/debug dinâmico
com ngrok, duas opções:

- **Opção A — hardcode temporário** (mais simples para testes):
  Edite `app/build.gradle.kts` → `debug` block:
  ```kotlin
  buildConfigField("String", "API_BASE_URL", "\"https://abc123.ngrok-free.app\"")
  ```
  Faça Sync + Run no Android Studio.

- **Opção B — variável em local.properties** (recomendado):
  Em `local.properties`:
  ```
  NGROK_URL=https://abc123.ngrok-free.app
  ```
  Em `build.gradle.kts`:
  ```kotlin
  val ngrokUrl = project.findProperty("NGROK_URL") as String? ?: "http://10.0.2.2:5001"
  buildConfigField("String", "API_BASE_URL", "\"$ngrokUrl\"")
  ```

**3. Rodar o app no emulador ou celular físico:**
- Pressiona ▶ Run no Android Studio
- O app se conecta ao Flask via ngrok

---

## Limitações do ngrok gratuito

| Limitação | Plano gratuito |
|-----------|----------------|
| URLs | Muda a cada reinício do script |
| Conexões simultâneas | 1 túnel ativo |
| Requests/minuto | 60 rpm |
| HTTPS | ✅ Incluído |

Para o MVP e testes isso é suficiente. Se precisar de URL fixa, o plano pago do
ngrok (~$8/mês) ou um deploy no Railway/Render resolve.

---

## Para o emulador Android (sem ngrok)

Quando estiver testando no emulador e o Flask estiver rodando localmente,
o IP especial `10.0.2.2` aponta para o `localhost` do seu PC:

```kotlin
// já configurado em build.gradle.kts debug block:
buildConfigField("String", "API_BASE_URL", "\"http://10.0.2.2:5001\"")
```

Basta rodar `python src/app.py` (sem ngrok) e o emulador já se conecta.

---

## Resumo de quando usar o quê

| Situação | Solução |
|----------|---------|
| Testando no emulador | `http://10.0.2.2:5001` — sem ngrok |
| Testando em celular físico na mesma rede Wi-Fi | IP local da máquina, ex: `http://192.168.1.100:5001` |
| Demonstração para outra pessoa / celular fora da rede | `run_with_ngrok.py` + URL gerada |
| App estável sem depender do PC ligado | Deploy Railway/Render (futuro) |
