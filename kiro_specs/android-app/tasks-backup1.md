# Implementation Plan: Android App for Electric Vehicle Charging Network

## Overview

This implementation plan transforms the existing Flask web application into a native Android application using Jetpack Compose, Clean Architecture, and offline-first principles. The app will integrate with the existing Backend API while providing native Android capabilities including offline data persistence, OpenRouteService map integration (primary), Google Maps API (future alternative), and multilingual support.

## Tasks

- [ ] 1. Set up project structure and core dependencies
  - Create Android project with Jetpack Compose
  - Configure Clean Architecture layers (data, domain, presentation)
  - Set up Hilt dependency injection modules
  - Configure Room database schema and entities
  - Add required dependencies (Retrofit, Moshi, OpenRouteService, Google Maps API for future)
  - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5, 8.7_

- [ ] 2. Implement authentication module
  - [ ] 2.1 Create authentication data models and API interfaces
    - Define LoginRequest, LoginResponse, User DTOs
    - Create AuthApi interface with login/register endpoints
    - _Requirements: 1.1, 1.2, 11.1_
  
  - [ ] 2.2 Implement SessionManager for secure token storage
    - Use Android Keystore for secure token storage
    - Implement token validation and expiration logic
    - _Requirements: 1.3, 13.2, 13.3_
  
  - [ ] 2.3 Create AuthRepository implementation
    - Implement login and register methods with API integration
    - Handle authentication errors and edge cases
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_
  
  - [ ]* 2.4 Write property test for authentication round trip
    - **Property 1: Authentication round trip**
    - **Validates: Requirements 1.1, 1.2, 1.3**
  
  - [ ]* 2.5 Write unit tests for SessionManager
    - Test token storage and retrieval
    - Test token expiration handling
    - _Requirements: 1.3, 13.2_

- [ ] 3. Implement charging points module
  - [ ] 3.1 Create charging points data models and API interfaces
    - Define ChargingPointDTO and related types
    - Create ChargingPointsApi interface with endpoints
    - _Requirements: 2.1, 2.2, 11.2_
  
  - [ ] 3.2 Implement Room database entities and DAOs
    - Create ChargingPointEntity with all required fields
    - Create ChargingPointsDao with CRUD operations
    - _Requirements: 7.2, 18.1, 18.2_
  
  - [ ] 3.3 Create data mappers for domain ↔ entity conversion
    - Implement ChargingPointMapper for bidirectional conversion
    - Handle AvailabilityStatus enum mapping
    - _Requirements: 2.4, 7.2_
  
  - [ ] 3.4 Implement ChargingPointsRepository with offline support
    - Implement remote data source with API integration
    - Implement local data source with Room database
    - Implement fallback logic (local first when offline)
    - _Requirements: 2.1, 2.2, 2.3, 5.1, 5.2, 18.1, 18.2_
  
  - [ ] 3.5 Create ChargingPointsViewModel with state management
    - Implement loading, success, and error states
    - Handle force refresh and caching logic
    - _Requirements: 2.1, 2.2, 2.3, 5.1, 5.2_
  
  - [ ]* 3.6 Write property test for charging point availability color coding
    - **Property 2: Charging point availability color coding**
    - **Validates: Requirements 2.4**
  
  - [ ]* 3.7 Write property test for offline data persistence
    - **Property 5: Offline data persistence**
    - **Validates: Requirements 2.3, 5.1, 5.2, 18.1, 18.2**
  
  - [ ]* 3.8 Write unit tests for ChargingPointsRepository
    - Test remote data fetching
    - Test local cache operations
    - Test offline fallback behavior
    - _Requirements: 2.1, 2.2, 2.3, 5.1, 5.2_

- [ ] 4. Implement map UI with charging points display
  - [ ] 4.1 Create OpenRouteService map integration setup
    - Configure OpenRouteService API key and permissions
    - Implement location permission handling
    - _Requirements: 8.1, 8.6, 8.7_
  
  - [ ] 4.2 Implement ChargingPointsFragment with map
    - Create map fragment with OpenRouteService integration
    - Implement charging point marker rendering
    - _Requirements: 2.1, 2.2, 2.3, 8.3_
  
  - [ ] 4.3 Implement charging point marker color coding
    - Implement green/red/orange/gray color coding based on availability
    - _Requirements: 2.4, 8.3_
  
  - [ ] 4.4 Create ChargingPointDetailDialog for popup information
    - Display all charging point details
    - Implement working/problem feedback buttons
    - _Requirements: 2.5, 4.1, 15.1, 15.2, 15.3_
  
  - [ ]* 4.5 Write unit tests for map UI components
    - Test marker rendering with different availability statuses
    - Test popup display with charging point data
    - _Requirements: 2.1, 2.4, 2.5_

- [ ] 5. Implement route planning module
  - [ ] 5.1 Create route data models and API interfaces
    - Define Route DTO and related types
    - Create RouteApi interface with OpenRouteService integration
    - _Requirements: 3.1, 3.2, 11.2, 8.7_
  
  - [ ] 5.2 Implement RouteRepository with offline support
    - Implement online route calculation via API
    - Implement offline route calculation fallback
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 5.2_
  
  - [ ] 5.3 Create RoutePlanningViewModel with state management
    - Implement route calculation state management
    - Handle origin/destination selection
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ] 5.4 Implement route display on map
    - Draw route path on OpenRouteService map
    - Display distance and duration information
    - _Requirements: 3.4, 3.5, 8.4, 8.7_
  
  - [ ]* 5.5 Write property test for route calculation consistency
    - **Property 6: Route calculation consistency**
    - **Validates: Requirements 3.2, 3.4, 3.5**
  
  - [ ]* 5.6 Write unit tests for RouteRepository
    - Test online route calculation
    - Test offline route calculation fallback
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [ ] 6. Implement feedback submission module
  - [ ] 6.1 Create feedback data models and API interfaces
    - Define FeedbackRequest, FeedbackResponse, FeedbackStats DTOs
    - Create FeedbackApi interface with endpoints
    - _Requirements: 4.1, 4.2, 11.3_
  
  - [ ] 6.2 Implement FeedbackRepository with sync queue
    - Implement immediate submission when online
    - Implement queue for offline submission
    - Implement sync manager for background synchronization
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 12.1, 12.2, 12.3, 12.4, 18.3_
  
  - [ ] 6.3 Create FeedbackViewModel with state management
    - Implement feedback submission state
    - Handle problem type selection
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_
  
  - [ ] 6.4 Implement ProblemSelectionDialog for problem reporting
    - Create dialog for problem type selection
    - Handle problem type submission
    - _Requirements: 4.3, 4.4, 4.5_
  
  - [ ]* 6.5 Write property test for feedback submission round trip
    - **Property 3: Feedback submission round trip**
    - **Validates: Requirements 4.2, 4.4, 4.5, 4.6, 12.1, 12.2, 12.3, 12.4**
  
  - [ ]* 6.6 Write unit tests for FeedbackRepository
    - Test immediate submission when online
    - Test queue creation when offline
    - Test synchronization logic
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 12.1, 12.2, 12.3, 12.4_

- [ ] 7. Implement settings and multilingual support
  - [ ] 7.1 Create SettingsRepository for user preferences
    - Implement language preference storage
    - Implement map type preference storage
    - _Requirements: 17.1, 17.2, 17.3_
  
  - [ ] 7.2 Implement multilingual resource management
    - Create strings.xml for English (en)
    - Create strings.xml for Portuguese (pt-BR)
    - Implement language detection and switching
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_
  
  - [ ] 7.3 Create SettingsFragment with UI
    - Implement language selection UI
    - Implement map type selection UI
    - _Requirements: 17.1, 17.2, 17.3_
  
  - [ ]* 7.4 Write property test for language detection and display
    - **Property 7: Language detection and display**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5, 6.6**
  
  - [ ]* 7.5 Write unit tests for SettingsRepository
    - Test language preference storage and retrieval
    - Test map type preference storage and retrieval
    - _Requirements: 17.1, 17.2, 17.3_

- [ ] 8. Implement search and filter functionality
  - [ ] 8.1 Create search and filter data models
    - Define search query and filter types
    - _Requirements: 16.1, 16.2, 16.3_
  
  - [ ] 8.2 Implement search and filter logic in repository
    - Implement name/address search filtering
    - Implement availability status filtering
    - _Requirements: 16.2, 16.3, 16.4, 16.5, 16.6_
  
  - [ ] 8.3 Create SearchBar UI component
    - Implement search input with debounce
    - Implement filter button and availability status selection
    - _Requirements: 16.1, 16.2, 16.3, 16.4, 16.5, 16.6_
  
  - [ ]* 8.4 Write property test for search filter round trip
    - **Property 4: Search filter round trip**
    - **Validates: Requirements 16.2, 16.3, 16.5**
  
  - [ ]* 8.5 Write unit tests for search and filter logic
    - Test name/address search filtering
    - Test availability status filtering
    - Test filter clearing behavior
    - _Requirements: 16.2, 16.3, 16.4, 16.5, 16.6_

- [ ] 9. Implement offline mode and connectivity detection
  - [ ] 9.1 Create connectivity detection utility
    - Implement network status monitoring
    - Implement offline/online state management
    - _Requirements: 5.5, 18.1, 18.2_
  
  - [ ] 9.2 Implement offline mode UI indicators
    - Display connectivity status to user
    - Indicate limited functionality when offline
    - _Requirements: 5.5, 9.4_
  
  - [ ] 9.3 Implement sync queue for feedback
    - Create FeedbackEntity with isSynced flag
    - Implement sync queue processing
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 18.3_
  
  - [ ]* 9.4 Write unit tests for connectivity detection
    - Test online/offline state detection
    - Test sync queue processing
    - _Requirements: 5.5, 12.1, 12.2, 12.3, 12.4, 18.1, 18.2, 18.3_

- [ ] 10. Implement user preferences and navigation
  - [ ] 10.1 Create user preference storage
    - Implement last location storage
    - Implement route preferences storage
    - _Requirements: 17.4, 17.5_
  
  - [ ] 10.2 Implement map click interaction for custom locations
    - Handle map tap for custom starting point
    - Find nearest charging point to custom location
    - _Requirements: 19.1, 19.2, 19.3, 19.4, 19.5, 19.6, 19.7, 8.7_
  
  - [ ] 10.3 Implement share route functionality
    - Generate shareable route content
    - Implement device share sheet integration
    - _Requirements: 20.1, 20.2, 20.3, 20.4, 20.5_
  
  - [ ]* 10.4 Write unit tests for user preferences
    - Test location storage and retrieval
    - Test route preferences storage
    - _Requirements: 17.4, 17.5_

- [ ] 10.5 (Future) Implement Google Maps API integration as alternative
  - [ ] 10.5.1 Add Google Maps API key configuration
    - Add google_maps_apikey to data/credentials/api_tokens.py
    - Implement feature flag for map provider selection
    - _Requirements: 8.7_
  
  - [ ] 10.5.2 Implement Google Maps integration alongside OpenRouteService
    - Create abstract map provider interface
    - Implement Google Maps provider
    - Implement provider switching logic
    - _Requirements: 8.7_
  
  - [ ] 10.5.3 Test both map providers
    - Verify OpenRouteService works as default
    - Verify Google Maps works when enabled
    - _Requirements: 8.1, 8.7_

- [ ] 11. Implement error handling and performance optimization
  - [ ] 11.1 Create error handling utilities
    - Implement AppError sealed class
    - Implement error mapping from API responses
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_
  
  - [ ] 11.2 Implement error UI components
    - Create error message display components
    - Implement retry mechanisms
    - _Requirements: 9.1, 9.2, 9.3, 9.4_
  
  - [ ] 11.3 Implement performance monitoring
    - Add timing for app launch
    - Add timing for map rendering
    - Add timing for route calculation
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5_
  
  - [ ]* 11.4 Write unit tests for error handling
    - Test error mapping for different HTTP status codes
    - Test error UI display
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_

- [ ] 12. Integration and wiring
  - [ ] 12.1 Wire all components together
    - Connect ViewModels to repositories
    - Connect UI to ViewModels
    - _Requirements: All requirements_
  
  - [ ] 12.2 Implement navigation between screens
    - Set up navigation graph
    - Implement deep linking for charging points
    - _Requirements: All requirements_
  
  - [ ]* 12.3 Write integration tests
    - Test complete authentication flow
    - Test charging point display and interaction
    - Test route planning end-to-end
    - Test feedback submission and sync
    - _Requirements: All requirements_

- [ ] 13. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 14. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

---

## Sprint 1 — Connector Reliability & Distance (Req 21–23)

- [ ] 15. Sprint 1 Foundation — Connector Reliability & Distance
  - [ ] 15.1 Criar branch `feature/sprint1-connector-reliability-distance`
    - Execute: `git checkout -b feature/sprint1-connector-reliability-distance`
    - _Requirements: 21, 22, 23_

  - [ ] 15.2 Estender `ChargingPointEntity` com campos de confiabilidade e uso
    - Adicionar colunas: `reliabilityScore: Float?`, `reliabilityStatus: String` (default `"gray"`), `lastCheckin: Long?`, `usageFrequency: String?`, `usageTrend: String?`
    - Criar migração Room (schema version bump)
    - Atualizar `ChargingPointMapper` para mapear os novos campos
    - _Requirements: 22.2, 22.3, 27.1, 27.3, 27.4_

  - [ ] 15.3 Criar `SyncQueueEntity` + `SyncQueueDao` em Room
    - Definir `SyncQueueEntity` com campos: `id`, `operationType` (FEEDBACK, CHECKIN, REPORT), `payload` (JSON), `createdAt`, `retryCount`, `status`
    - Implementar `SyncQueueDao` com `insert`, `getPending`, `markSynced`, `delete`
    - _Requirements: 24.7, 26.8, 28.7_

  - [ ] 15.4 Implementar `ConnectorFilterViewModel` + `ConnectorFilterBottomSheet`
    - Criar `ConnectorFilterViewModel` com `StateFlow<Set<ConnectorType>>`; persistir/restaurar estado via chave `"connector_filter"` em `user_preferences`
    - Criar `ConnectorFilterBottomSheet` Composable com checkboxes multi-seleção para Type1, Type2, CCS, CHAdeMO, Tesla, GB/T
    - Adicionar badge no FAB do `MapScreen` exibindo contagem de filtros ativos
    - Combinar filtro com `Flow<List<ChargingPoint>>` do Room via `combine {}`
    - _Requirements: 21.1, 21.2, 21.3, 21.4, 21.5, 21.6, 21.7_

  - [ ] 15.5 Implementar `MarkerIconProvider` para ícones de confiabilidade
    - Criar `MarkerIconProvider` object que mapeia `reliabilityStatus: String` → `Color` (green/yellow/red/gray)
    - Criar `ReliabilityBadge` Composable para exibir percentual exato no painel de detalhe
    - Atualizar renderização de marcadores no mapa para aplicar a cor de confiabilidade
    - _Requirements: 22.1, 22.3, 22.4_

  - [ ] 15.6 Implementar `DistanceCalculator`, `LocationTracker` e `DistanceFormatter`
    - Implementar `DistanceCalculator` UseCase com fórmula de Haversine on-device
    - Implementar `LocationTracker` usando `FusedLocationProviderClient`; emitir `Flow<Location>` apenas quando delta > 50m
    - Implementar `DistanceFormatter` utilitário: `< 10 km` → uma casa decimal ("1,4 km"); `≥ 10 km` → inteiros ("15 km")
    - Verificar permissão `ACCESS_FINE_LOCATION`; exibir `"Distância indisponível"` se negada
    - _Requirements: 23.1, 23.2, 23.3, 23.4, 23.5_

  - [ ]* 15.7 Teste de propriedade Property 9 — Haversine não-negativo e simétrico
    - **Property 9: Para quaisquer coordenadas válidas, `haversine(a, b) >= 0` e `haversine(a, b) == haversine(b, a)`**
    - **Validates: Requirements 23.1**

  - [ ]* 15.8 Teste de propriedade Property 10 — classificação de confiabilidade exaustiva
    - **Property 10: Para qualquer `reliabilityScore` e contagem de feedbacks, exatamente um dos status (green/yellow/red/gray) é atribuído**
    - **Validates: Requirements 22.3**

  - [ ]* 15.9 Teste de propriedade Property 13 — round-trip filtro de conector
    - **Property 13: Salvar um conjunto de filtros e restaurá-lo da `user_preferences` retorna o conjunto idêntico**
    - **Validates: Requirements 21.6, 21.7**

  - [ ]* 15.10 Teste de propriedade Property 14 — filtro exclui apenas incompatíveis
    - **Property 14: Para qualquer seleção de tipos de conector não vazia, nenhum ponto incompatível aparece nos resultados**
    - **Validates: Requirements 21.3**

  - [ ]* 15.11 Teste de propriedade Property 15 — badge reflete contagem exata
    - **Property 15: O número exibido no badge do FAB é sempre igual ao tamanho do conjunto de filtros ativos**
    - **Validates: Requirements 21.4**

  - [ ]* 15.12 Teste de propriedade Property 16 — formatação de distância
    - **Property 16: Para qualquer distância `d >= 0`, `DistanceFormatter` nunca lança exceção e respeita as regras de formatação (1 decimal se d < 10, inteiro se d >= 10)**
    - **Validates: Requirements 23.4**

- [ ] 16. Checkpoint Sprint 1
  - Ensure all Sprint 1 tests pass (grupos 15.1–15.12). Ask the user if questions arise.

---

## Sprint 2 — Detail & Feedback (Req 24–25)

- [ ] 17. Sprint 2 Detail & Feedback
  - [ ] 17.1 Criar branch `feature/sprint2-detail-feedback`
    - Execute: `git checkout -b feature/sprint2-detail-feedback`
    - _Requirements: 24, 25_

  - [ ] 17.2 Estender `FeedbackEntity` e `FeedbackRepository.submitEnhancedFeedback()`
    - Adicionar colunas `problemType: String?` e `comment: String?` em `FeedbackEntity`
    - Criar migração Room para a nova versão de schema
    - Implementar `FeedbackRepository.submitEnhancedFeedback(pointId, type, problemType?, comment?)`; quando offline, inserir em `SyncQueueEntity` com `operationType = "FEEDBACK"`
    - _Requirements: 24.1, 24.2, 24.6, 24.7_

  - [ ] 17.3 Criar `FeedbackFormSheet` Composable
    - Radio buttons "Funcionando" / "Problema"
    - Dropdown `ProblemType` condicional (visível apenas quando "Problema" selecionado): broken, occupied, access_issues, payment_issues, cable_issues, slow_charging, other
    - `TextField` para comentário opcional com contador de caracteres (máx. 500)
    - Botão "Enviar" habilitado apenas quando validação passa (Problem_Type obrigatório se "Problema")
    - _Requirements: 24.1, 24.2, 24.3, 24.4, 24.5_

  - [ ] 17.4 Implementar `DetailViewModel` consumindo `GET /app/api/points/<id>`
    - Expor `StateFlow<DetailUiState>` com loading/success/error
    - Atualizar dados (incluindo indicador de confiabilidade) após submissão de feedback
    - _Requirements: 25.1, 22.5_

  - [ ] 17.5 Criar `ChargingPointDetailSheet` Composable
    - Exibir todos os campos: nome, endereço, tipos de conector, potência, status de disponibilidade, indicador de confiabilidade, distância, horário de funcionamento, amenidades
    - `LazyColumn` com os 20 feedbacks mais recentes (tipo, Problem_Type, comentário, timestamp relativo)
    - Métricas de uso: último check-in, `Usage_Frequency`, `Usage_Trend`
    - Botões "Navegar" e "Compartilhar"
    - _Requirements: 25.1, 25.2, 25.3, 25.4, 25.5_

  - [ ] 17.6 Implementar botão "Navegar"
    - Abrir coordenadas no app de navegação preferido via `Intent(ACTION_VIEW, "geo:<lat>,<lon>?q=<lat>,<lon>")`
    - Tratar `ActivityNotFoundException` exibindo mensagem ao usuário
    - _Requirements: 25.6_

  - [ ] 17.7 Implementar botão "Compartilhar"
    - Usar `ShareCompat.IntentBuilder` para abrir o share sheet nativo com nome, endereço e coordenadas do ponto
    - _Requirements: 25.7_

  - [ ]* 17.8 Teste de propriedade Property 11 — rejeição de Problem sem Problem_Type
    - **Property 11: Para qualquer submissão com `feedbackType = "problem"` e `problemType` nulo ou vazio, o botão de envio permanece desabilitado**
    - **Validates: Requirements 24.2, 24.5**

  - [ ]* 17.9 Teste de propriedade Property 18 — detail panel exibe 20 feedbacks mais recentes
    - **Property 18: Para qualquer lista de feedbacks de tamanho n, o painel de detalhe exibe exatamente `min(n, 20)` entradas ordenadas do mais recente para o mais antigo**
    - **Validates: Requirements 25.4**

- [ ] 18. Checkpoint Sprint 2
  - Ensure all Sprint 2 tests pass (grupos 17.1–17.9). Ask the user if questions arise.

---

## Sprint 3 — Check-ins, Reports & Sync (Req 26–28)

- [ ] 19. Sprint 3 Check-ins, Reports & Sync
  - [ ] 19.1 Criar branch `feature/sprint3-checkins-reports`
    - Execute: `git checkout -b feature/sprint3-checkins-reports`
    - _Requirements: 26, 27, 28_

  - [ ] 19.2 Criar `CheckInEntity` + `CheckInDao` em Room
    - Definir `CheckInEntity` com campos: `id`, `pointId`, `userId`, `notes: String?`, `checkedInAt: Long`, `checkedOutAt: Long?`, `duration: Long?`, `isSynced: Boolean`
    - Implementar `CheckInDao` com `insert`, `update`, `getByUser`, `getActive`
    - _Requirements: 26.1, 26.2, 26.3_

  - [ ] 19.3 Implementar `CheckInRepository`
    - `checkIn(pointId, userId, notes?)`: insere local + `POST /app/api/checkins`; se offline, enfileira em `SyncQueueEntity`
    - `checkOut(checkInId)`: atualiza `checkedOutAt` e `duration` local + `POST /app/api/checkins/{id}/checkout`; se offline, enfileira em `SyncQueueEntity`
    - _Requirements: 26.2, 26.5, 26.7, 26.8_

  - [ ] 19.4 Criar `CheckInViewModel` com estado e contador de duração
    - Expor `StateFlow<CheckInUiState>` com estados: idle, active (check-in em andamento), checked-out
    - Contador de duração em tempo real usando `Flow` + `System.currentTimeMillis()`
    - _Requirements: 26.1, 26.4, 26.5_

  - [ ] 19.5 Criar `CheckInHistoryScreen`
    - `LazyColumn` paginada via Paging 3 exibindo histórico de check-ins do usuário
    - Exibir: nome do ponto, data/hora de check-in, duração, notas
    - _Requirements: 26.6_

  - [ ] 19.6 Criar `UsageMetricsCard` Composable
    - Exibir ícone + label colorido para `usageFrequency` (Nunca/Raramente/Ocasionalmente/Frequentemente)
    - Exibir ícone + label colorido para `usageTrend` (Crescendo/Estável/Caindo)
    - _Requirements: 27.1, 27.2, 27.3, 27.4, 27.5_

  - [ ] 19.7 Criar `InconsistencyReportEntity` + `ReportRepository`
    - Definir `InconsistencyReportEntity` com campos: `id`, `pointId`, `userId`, `inconsistencyType`, `description`, `status`, `createdAt`, `isSynced`
    - Implementar `ReportRepository.submitReport(pointId, type, description)`: insere local + `POST /app/api/reports`; se offline, enfileira em `SyncQueueEntity` com `operationType = "REPORT"`
    - _Requirements: 28.1, 28.2, 28.5, 28.6, 28.7_

  - [ ] 19.8 Criar `ReportFormSheet` Composable
    - Dropdown com tipos de inconsistência: localização errada, conector incorreto, potência errada, informação desatualizada, não existe, endereço incorreto, outro
    - `TextField` para descrição (mín. 1, máx. 500 chars) com contador de caracteres
    - Validação: ambos os campos obrigatórios antes de habilitar "Enviar"
    - _Requirements: 28.2, 28.3, 28.4, 28.5_

  - [ ] 19.9 Criar `MyReportsScreen`
    - `LazyColumn` exibindo `InconsistencyReport` do usuário
    - Status colorido via `Chip`: pending (cinza), reviewed (amarelo), resolved (verde), rejected (vermelho)
    - _Requirements: 28.8_

  - [ ] 19.10 Implementar `SyncManager` como `CoroutineWorker` com WorkManager
    - Registrar `PeriodicWorkRequest` com intervalo de 15 minutos, constraint `CONNECTED` e `exponential backoff`
    - Processar toda a `SyncQueueEntity` pendente (FEEDBACK, CHECKIN, REPORT) ao executar
    - Marcar itens como sincronizados ou incrementar `retryCount` em caso de falha
    - _Requirements: 24.7, 26.8, 28.7_

  - [ ]* 19.11 Teste de propriedade Property 12 — integridade do check-in em Room
    - **Property 12: Para qualquer check-in inserido em Room, o registro pode ser recuperado com todos os campos íntegros e `checkedOutAt` começa como nulo**
    - **Validates: Requirements 26.2**

  - [ ]* 19.12 Teste de propriedade Property 17 — SyncQueue round-trip offline→online
    - **Property 17: Para qualquer item enfileirado em `SyncQueueEntity` enquanto offline, após `SyncManager.doWork()` bem-sucedido, o item é marcado como sincronizado e não é reenviado**
    - **Validates: Requirements 24.7, 26.8, 28.7**

  - [ ]* 19.13 Teste de propriedade Property 19 — `checkedOutAt >= checkedInAt`
    - **Property 19: Para qualquer check-out válido, `checkedOutAt >= checkedInAt` e `duration = checkedOutAt - checkedInAt >= 0`**
    - **Validates: Requirements 26.5**

  - [ ]* 19.14 Teste de propriedade Property 20 — rejeição de reporte incompleto
    - **Property 20: Para qualquer combinação onde `inconsistencyType` é nulo/vazio ou `description` está vazia, o botão "Enviar" permanece desabilitado**
    - **Validates: Requirements 28.5**

- [ ] 20. Checkpoint Final — Ensure all tests pass
  - Ensure all tests pass (grupos 1–19), ask the user if questions arise.

- [ ] 21. Build and Release — APK Production for Android Device Installation
  - [ ] 21.1 Configure release build signing
    - Generate keystore file with `keytool` for APK signing (debug key for initial testing, release key for production)
    - Store keystore securely; document location and passwords in secure vault (NOT in source control)
    - Configure `build.gradle.kts` with `signingConfigs` block referencing keystore properties
    - _Requirements: APK Production_

  - [ ] 21.2 Optimize build configuration for release
    - Enable ProGuard/R8 code shrinking and obfuscation in `build.gradle.kts`
    - Configure `releaseImplementation` dependencies (remove debug/testing libraries)
    - Set `minifyEnabled = true` and `shrinkResources = true` for release build type
    - _Requirements: APK Production_

  - [ ] 21.3 Build release APK
    - Execute `./gradlew assembleRelease` to generate unsigned APK
    - Or use Android Studio: Build → Generate Signed Bundle / APK → select Release build type
    - Verify APK generated in `app/build/outputs/apk/release/`
    - _Requirements: APK Production_

  - [ ] 21.4 Sign and align APK
    - Sign APK using `jarsigner` tool with keystore: `jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 -keystore keystore.jks app-unsigned.apk alias_name`
    - Align APK with `zipalign` utility: `zipalign -v 4 app-signed.apk app-release.apk`
    - Verify alignment with `zipalign -c -v 4 app-release.apk`
    - _Requirements: APK Production_

  - [ ] 21.5 Create APK distribution package
    - Generate final APK file: `app-release-X.Y.Z.apk` (versioned with app version code)
    - Create `release-notes.md` with version history, bug fixes, and new features
    - Generate `build-info.txt` with build date, version code, target Android version, and signing certificate fingerprint
    - _Requirements: APK Production_

  - [ ] 21.6 Test APK on physical Android device
    - Install APK on test device: `adb install app-release.apk`
    - Perform smoke testing on target device (API 26+ as specified in requirements)
    - Verify app launches, authentication works, map displays, and core features function
    - Test on both phones and tablets to ensure compatibility
    - _Requirements: APK Production_

  - [ ] 21.7 Create APK installation guide
    - Document installation steps: download APK, enable Unknown Sources in settings, tap APK to install
    - Create troubleshooting guide for common issues (insufficient storage, install failed, app crashes on launch)
    - Provide device requirements (minimum Android API 26, recommended minimum 2GB RAM)
    - Document how to report bugs and collect logs for support
    - _Requirements: APK Production_

  - [ ] 21.8 Set up CI/CD pipeline for APK builds (optional future)
    - Configure GitHub Actions or GitLab CI to build release APK on tag push
    - Automate APK signing and upload to artifact repository
    - Store secure secrets (keystore password) in CI/CD platform vault
    - _Requirements: APK Production (future enhancement)_

- [ ] 22. Release — APK Distribution
  - [ ] 22.1 Create release artifacts
    - Package final APK with `release-notes.md`, `build-info.txt`, and installation guide
    - Generate QR code pointing to APK download location (internal server or cloud storage)
    - Create versioned release folder: `releases/v1.0.0/` with APK and documentation
    - _Requirements: APK Distribution_

  - [ ] 22.2 Document release procedure
    - Write runbook for releasing APK to testers/end users
    - Include rollback procedure if issues arise
    - Document how to collect device logs and crash reports for debugging
    - _Requirements: APK Distribution_

  - [ ] 22.3 Distribute APK to QA and testers
    - Share APK download link via secure channel (internal portal, email, or cloud storage)
    - Collect feedback, bug reports, and device compatibility information
    - Track installation and usage metrics (if analytics enabled)
    - _Requirements: APK Distribution_

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- The implementation follows Clean Architecture with clear separation of concerns
- Offline-first approach ensures functionality without internet connectivity
- Security is prioritized with Android Keystore for token storage and HTTPS for all communications

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1", "1.2", "1.3", "1.4", "1.5"] },
    { "id": 1, "tasks": ["2.1", "3.1", "5.1", "6.1", "7.1", "8.1", "9.1", "10.1", "10.5.1"] },
    { "id": 2, "tasks": ["2.2", "3.2", "3.3", "5.2", "6.2", "7.2", "8.2", "9.2", "10.2", "10.5.2"] },
    { "id": 3, "tasks": ["2.3", "3.4", "4.1", "5.3", "6.3", "7.3", "8.3", "9.3", "10.3", "10.5.3"] },
    { "id": 4, "tasks": ["2.4", "2.5", "3.5", "4.2", "4.3", "4.4", "5.4", "6.4", "8.4", "8.5", "9.4", "10.4", "11.1", "11.2"] },
    { "id": 5, "tasks": ["3.6", "3.7", "3.8", "5.5", "5.6", "6.5", "6.6", "7.4", "7.5", "11.3", "12.1"] },
    { "id": 6, "tasks": ["4.5", "12.2"] },
    { "id": 7, "tasks": ["12.3", "13", "14"] },
    { "id": 8, "tasks": ["15.1"] },
    { "id": 9, "tasks": ["15.2", "15.3"] },
    { "id": 10, "tasks": ["15.4", "15.5", "15.6"] },
    { "id": 11, "tasks": ["15.7", "15.8", "15.9", "15.10", "15.11", "15.12"] },
    { "id": 12, "tasks": ["17.1"] },
    { "id": 13, "tasks": ["17.2"] },
    { "id": 14, "tasks": ["17.3", "17.4"] },
    { "id": 15, "tasks": ["17.5", "17.6", "17.7"] },
    { "id": 16, "tasks": ["17.8", "17.9"] },
    { "id": 17, "tasks": ["19.1"] },
    { "id": 18, "tasks": ["19.2", "19.3"] },
    { "id": 19, "tasks": ["19.4", "19.5", "19.6", "19.7", "19.8"] },
    { "id": 20, "tasks": ["19.9", "19.10"] },
    { "id": 21, "tasks": ["19.11", "19.12", "19.13", "19.14"] }
  ]
}
```