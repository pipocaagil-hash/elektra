# ÉPICO: App Web de Recarga EV — Desktop

> **V3** — Atualizado para refletir a plataforma web Flask (desktop, online-first).
> A versão Android nativa foi arquivada. Esta versão cobre a integração dos três sprints de novas funcionalidades sobre a base Flask+SQLite existente.

---

## SPRINT 0 — Infraestrutura base (pré-requisito)

> Sem branch dedicada — trabalho sobre `main` antes de qualquer feature.

### CARD 1 — Migração do schema do banco de dados

**Subtasks**

* Adicionar helper `_add_column_if_missing()` em `db_helpers.py`
* Adicionar colunas em `points`: `reliability_score`, `reliability_status`, `last_checkin`, `operating_hours`, `amenities`
* Adicionar coluna `comment` em `point_feedback`
* Criar tabelas novas: `checkins`, `inconsistency_reports`, `user_preferences`

**Critérios de aceite**

* `init_db()` executa sem erros em banco vazio e em banco existente
* Nenhuma dado existente é perdido ao rodar a migração
* Todas as tabelas e colunas novas estão presentes após execução

---

### CARD 2 — Modelos de dados Python

**Subtasks**

* Criar `src/models.py` com dataclasses: `ChargingPointSummary`, `FeedbackSubmission`, `CheckIn`, `InconsistencyReport`, `UserPreferences`

**Critérios de aceite**

* Dataclasses instanciáveis sem erros
* Campos tipados corretamente
* Independentes de UI e banco

---

### CARD 3 — Blueprint de API e infraestrutura de segurança

**Subtasks**

* Criar `src/core/api_blueprint.py` com Blueprint registrado em `/app/api`
* Registrar blueprint em `web_server.py`
* Criar `src/utils/validators.py` com `sanitize_text()`, `generate_csrf_token()`, `validate_csrf_token()`
* Injetar token CSRF via `before_request` e `<meta name="csrf-token">` no template base
* Implementar rate limiter (janela deslizante, 10 req/s por usuário)
* Configurar cookies de sessão: `HttpOnly`, `SameSite=Lax`, `Secure` condicional
* Registrar handler global de erros (JSON para `/app/api/*`, flash para páginas)

**Critérios de aceite**

* Blueprint registrado e acessível
* CSRF rejeitado com 403 em POST sem token
* Rate limit retorna 429 ao exceder 10 req/s
* Cookies de sessão com flags corretas
* Erros não expõem stack trace ao cliente

---

## SPRINT 1 — Fundação: filtro, confiabilidade e distância

> Branch: `git checkout -b feature/sprint1-foundation`

### CARD 4 — US-003: Filtrar por tipo de conector

**Subtasks**

* Implementar `GET /app/api/charging-points` com parâmetro `connectors[]` e `min_reliability`
* Armazenar `filter_state` na session do Flask
* Implementar `GET/POST /app/api/session/filters` para leitura/escrita do estado de filtro
* Criar `FilterPanel.js`: painel esquerdo com checkboxes (Type 1, Type 2, CCS, CHAdeMO, Tesla, GB/T)
* Botão "Limpar Filtros", badge de contagem de filtros ativos, debounce 300ms no AJAX
* Atualizar `main_app.html` para incluir o painel

**Critérios de aceite**

* Mapa exibe apenas pontos com o conector selecionado
* Atualização em até 1 segundo via AJAX
* Filtro persiste ao navegar entre páginas na mesma sessão
* Badge mostra contagem correta de filtros ativos

---

### CARD 5 — US-002: Indicador de confiabilidade do ponto

**Subtasks**

* Implementar `calculate_reliability(working_count, problem_count)` em `db_helpers.py`
* Atualizar `insert_feedback()` para recalcular e cachear score em `points`
* Criar `MarkerManager.js`: ícones coloridos por `reliability_status` (verde/amarelo/vermelho/cinza)
* Exibir contagem de "funcionando" e "problema" nos tooltips dos marcadores
* Exibir timestamp do último feedback em formato relativo ("há 2 horas")

**Critérios de aceite**

* Score = working / total (mín. 5 avaliações para exibir)
* Verde > 70%, Amarelo 40–70%, Vermelho < 40%
* "Dados insuficientes" para menos de 5 avaliações
* Marcador atualiza após novo feedback (sem reload)

---

### CARD 6 — US-006: Visualizar distância até o ponto

**Subtasks**

* Criar `DistanceCalc.js`: fórmula Haversine em JS, espelhando `calc_functions.py`
* Usar `navigator.geolocation.watchPosition` para atualizar quando usuário move > 50m
* Implementar `formatDistance(km, unit)`: 1 decimal < 10, inteiro ≥ 10
* Exibir "Distância indisponível" se permissão negada
* Mensagem explicativa antes de solicitar permissão do browser

**Critérios de aceite**

* Distância exibida no tooltip e no painel de detalhe
* Atualiza ao mover > 50m sem reload de página
* Funciona sem distância quando permissão negada
* Precisão dentro de 50 metros da distância real

---

### CARD 7 — Testes de propriedade — Sprint 1

**Subtasks**

* `test_reliability.py`: Propriedades 5, 6, 7 (score, threshold, classificação)
* `test_haversine.py`: Propriedade 8 (não-negatividade, simetria, identidade)
* `test_distance_format.py`: Propriedade 9 (precisão de formatação)
* `test_filter_logic.py`: Propriedade 1 (filtro retorna só pontos com conector selecionado)
* `test_api_filter.py`: Propriedades 2, 3, 4 (round-trip de session, contagem de badge, total)

**Critérios de aceite**

* Todos os testes passando com `pytest --hypothesis-seed=0`
* Mínimo 200 exemplos por propriedade
* Nenhum falso positivo

---

### CHECKPOINT — Sprint 1

* Todos os testes passando
* Filtro, confiabilidade e distância funcionais em emulador/browser desktop
* Branch `feature/sprint1-foundation` pronta para revisão

---

## SPRINT 2 — Experiência principal: detalhe e feedback

> Branch: `git checkout -b feature/sprint2-detail-feedback`

### CARD 8 — US-004/US-001: Detalhe do ponto e avaliações recentes

**Subtasks**

* Implementar `GET /app/api/points/<id>`: retornar todos os campos + `feedback_history` (20 mais recentes) + `usage_frequency` + `usage_trend`
* Criar `DetailPanel.js`: painel deslizante à direita, abre ao clicar no marcador
* Exibir: nome, endereço, conector, potência, disponibilidade, horário, comodidades
* Exibir: indicador de confiabilidade, contagens, histórico de feedback rolável
* Botão "Navegar" abre serviço externo preferido em nova aba (Google Maps / Waze / OSM)
* Botão "Compartilhar" copia permalink para clipboard
* Timestamps em formato relativo ("há 3 dias")

**Critérios de aceite**

* Painel abre em até 1 segundo ao clicar no marcador
* Todos os campos disponíveis exibidos
* Botão "Navegar" funcional para os 3 serviços
* Botão "Compartilhar" copia link correto
* Fechar painel retorna foco para o mapa

---

### CARD 9 — US-001: Envio de avaliação aprimorado

**Subtasks**

* Implementar `POST /app/api/feedback` com validação server-side
* Criar `FeedbackForm.js`: radio buttons Funcionando/Problema, dropdown de tipo de problema (condicional), textarea de comentário com contador (500 chars)
* Validação client-side e server-side
* AJAX com header CSRF → toast de confirmação → atualiza marcador e contadores sem reload

**Critérios de aceite**

* "Problema" exige seleção de tipo de problema
* Comentário aceita até 500 caracteres
* Confirmação exibida ao enviar com sucesso
* Indicador de confiabilidade e contadores atualizados imediatamente
* Redireciona para login se não autenticado

---

### CARD 10 — Métricas de uso (backend)

**Subtasks**

* Implementar `calculate_usage_frequency(point_id)` em `db_helpers.py`
* Implementar `calculate_usage_trend(point_id)` em `db_helpers.py`
* Integrar ambas no endpoint `GET /app/api/points/<id>`

**Critérios de aceite**

* `never` quando sem check-ins
* `rarely` < 0,5 check-ins/dia, `occasionally` 0,5–2,0, `frequently` > 2,0
* Tendência `increasing` ≥ 20% alta, `decreasing` ≥ 20% queda, `stable` demais
* Resultado exibido no painel de detalhe com código de cores

---

### CARD 11 — Testes de propriedade — Sprint 2

**Subtasks**

* `test_usage_metrics.py`: Propriedades 13, 14 (frequência e tendência de uso)
* `test_api_feedback.py`: Propriedades 10, 11 (validação de feedback e tamanho de comentário)
* `test_api_auth.py`: Propriedade 16 (endpoints protegidos retornam 401 sem sessão)

**Critérios de aceite**

* Todos os testes passando
* Rejeição de "Problema" sem tipo confirmada em 200+ exemplos
* Todos os endpoints protegidos testados

---

### CHECKPOINT — Sprint 2

* Todos os testes passando
* Painel de detalhe, envio de feedback e métricas funcionais
* Branch `feature/sprint2-detail-feedback` pronta para revisão

---

## SPRINT 3 — Colaboração: check-in, reports e configurações

> Branch: `git checkout -b feature/sprint3-checkins-reports`

### CARD 12 — US-009: Registrar check-in

**Subtasks**

* Implementar `POST /app/api/checkins` (com validação de notes ≤ 200 chars)
* Implementar `POST /app/api/checkins/<id>/checkout` (retorna duração em minutos)
* Implementar `GET /app/checkins/history` (tabela paginada em Jinja2, 50/página)
* Criar `CheckInForm.js`: botão "Check-in" → muda para "Check-out" após registro, textarea de notas com contador, toast de confirmação com duração

**Critérios de aceite**

* Check-in salvo com timestamp, user e point_id corretos
* `last_checkin` do ponto atualizado imediatamente
* Check-out registra duração corretamente
* Histórico de check-ins acessível e paginado
* Redireciona para login se não autenticado

---

### CARD 13 — US-007: Visualizar última utilização

**Subtasks**

* Exibir `last_checkin` no painel de detalhe em formato relativo
* Exibir `usage_frequency` com ícone e código de cores
* Exibir `usage_trend` (crescendo / estável / caindo)
* Exibir "Nunca utilizado" quando sem check-ins

**Critérios de aceite**

* Timestamp em formato relativo ("há 2 horas")
* Frequência e tendência exibidas com visual claro
* "Nunca utilizado" para pontos sem check-in

---

### CARD 14 — US-008: Reportar inconsistências

**Subtasks**

* Implementar `POST /app/api/reports` com validação de tipo e descrição (1–500 chars)
* Implementar `GET /app/reports/my-reports` (tabela com status: pendente/revisado/resolvido/rejeitado)
* Implementar notificação de email ao admin via `smtplib` (opcional — silencioso sem SMTP configurado)
* Criar `ReportForm.js`: dropdown de tipo de inconsistência, textarea com contador, AJAX + toast

**Critérios de aceite**

* Report salvo com tipo, descrição e status "pendente"
* "Meus Reports" exibe histórico com status atualizado
* Email enviado ao admin se SMTP configurado (ignorado se não configurado)
* Redireciona para login se não autenticado

---

### CARD 15 — US-005: Preferências e configurações do usuário

**Subtasks**

* Implementar `get_user_preferences()` e `upsert_user_preferences()` em `db_helpers.py`
* Implementar `GET/POST /app/settings` (Jinja2 + AJAX para salvar sem reload)
* Tela: unidade de distância (km/milhas), idioma (pt-BR/en), app de navegação preferido
* Exibir versão e build no rodapé da tela de configurações

**Critérios de aceite**

* Preferências salvas por usuário no banco
* Mudança aplicada imediatamente sem reload de página
* Serviço de navegação preferido usado no botão "Navegar"
* Versão do app exibida corretamente

---

### CARD 16 — Testes de propriedade — Sprint 3

**Subtasks**

* `test_validators.py`: Propriedade 15 (sanitização remove HTML de campos livres)
* `test_api_checkin.py`: Propriedade 12 (integridade do registro de check-in)

**Critérios de aceite**

* Campos com HTML tags resultam em entidades escapadas
* Check-in persistido com dados corretos confirmado em 200+ exemplos

---

### CHECKPOINT FINAL — Sprint 3

* Todos os testes passando nos três sprints
* Todas as rotas registradas e acessíveis
* `init_db()` funcional em banco vazio e existente
* Branch `feature/sprint3-checkins-reports` pronta para revisão

---

## Dependências principais

* CARD 5 (confiabilidade) depende de CARD 4 (filtro/listagem)
* CARD 8 (detalhe) depende de CARD 5 e CARD 6 (confiabilidade + distância)
* CARD 13 (última utilização) depende de CARD 12 (check-in)
* CARD 10 (métricas) depende de CARD 12 (check-in como fonte de dados)

---

## Resumo para o time

| Sprint | Entrega |
|--------|---------|
| Sprint 0 | Remove risco técnico — banco, modelos, segurança |
| Sprint 1 | Filtro por conector, confiabilidade e distância no mapa |
| Sprint 2 | Detalhe completo do ponto, envio de avaliação, métricas de uso |
| Sprint 3 | Check-in, reports de inconsistência, preferências do usuário |

---

> **Diferenças em relação à V2:**
> - Plataforma alterada de Android nativo para Web App Flask (desktop, online-first)
> - CARDs 1–3 da V2 (setup Android, MVVM, Room) substituídos por infraestrutura Flask
> - CARDs 4–6 de migração Android substituídos por migração de schema SQLite
> - "Nova funcionalidade 3–7" detalhadas: check-in, reports, configurações, email admin
> - Branches git explicitadas por sprint
> - Testes de propriedade (Hypothesis/PBT) adicionados como cards dedicados
> - HTTPS mantido como opcional (sem alteração no `web_server.py` existente)
