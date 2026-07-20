# Android App Mockups - Elektra EV

## 📱 Mockups HTML em Inglês e Português

**Base**: Projeto web `elektra` (`d:\POCS\elektra-app\elektra`)
**Status**: **Task 1 - 8/8 mockups concluídos** (apenas mockups, sem implementação)

## 📁 Estrutura de Arquivos

| Arquivo | Status | Idiomas | Descrição | Features | Screenshot |
|---------|--------|---------|-----------|----------|------------|
| `index.html` | ✅ | PT-BR, EN | Página principal dos mockups | Navegação para todos os mockups | - |
| `login-mockup.html` | ✅ | PT-BR, EN | Tela de login adaptada do web app | Validação, gradient design, language toggle | `mockups-png/login-mockup-pt-BR.png` |
| `map-mockup.html` | ✅ | PT-BR, EN | Mapa baseado no Leaflet web app | Markers coloridos, FABs, bottom nav | `mockups-png/map-mockup-pt-BR.png` |
| `filter-mockup.html` | ✅ | PT-BR, EN | Filter bottom sheet (Android) | 6 tipos de conector, contador ativo | `mockups-png/filter-mockup-pt-BR.png` |
| `detail-mockup.html` | ✅ | PT-BR, EN | Detail panel (Android slide-in) | Info completa, badges, botões ação | `mockups-png/detail-mockup-pt-BR.png` |
| `feedback-mockup.html` | ✅ | PT-BR, EN | Feedback form (Android modal) | Radio buttons, dropdown problema | `mockups-png/feedback-mockup-pt-BR.png` |
| `checkin-mockup.html` | ✅ | PT-BR, EN | Check-in screen (Android) | Contador duração, notas | `mockups-png/checkin-mockup-pt-BR.png` |
| `reports-mockup.html` | ✅ | PT-BR, EN | Reports screen (Android) | Lista reportes, status colorido | `mockups-png/reports-mockup-pt-BR.png` |
| `settings-mockup.html` | ✅ | PT-BR, EN | Settings screen (Android) | Idiomas, unidades, navegação | `mockups-png/settings-mockup-pt-BR.png` |

## 🎯 Como Usar

1. **Abra `index.html`** no navegador para ver todos os mockups
2. **Clique em qualquer mockup** para visualizar
3. **Teste interações**:
   - Login: `admin` / `password123`
   - Map: Clique nos markers para popups
   - Filter: Selecione tipos de conector
   - Feedback: Selecione "Funcionando" ou "Problema"
4. **Troque de idioma** usando botões PT/EN em cada mockup

## 🔗 Links Diretos

- [Página Principal](index.html)
- [Login Screen](login-mockup.html)
- [Map Screen](map-mockup.html)
- [Filter Bottom Sheet](filter-mockup.html)
- [Detail Panel](detail-mockup.html)
- [Feedback Form](feedback-mockup.html)
- [Check-in Screen](checkin-mockup.html)
- [Reports Screen](reports-mockup.html)
- [Settings Screen](settings-mockup.html)

## 🎨 Design Baseado no Web App

### Cores (herdadas do web app)
- **Primary Gradient**: `#667eea` → `#764ba2`
- **Markers**:
  - Verde: `#28a745` (Livre)
  - Vermelho: `#dc3545` (Ocupado)
  - Laranja: `#fd7e14` (Manutenção)
  - Cinza: `#6c757d` (Desativado)

### Fontes
- Sistema: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto`
- Tamanhos consistentes com web app

### Adaptações Android
- Bottom navigation (5 items)
- FAB (Floating Action Button)
- Bottom sheets
- Material Design components
- Slide-in panels

## 🌐 Suporte a Idiomas

Todos os mockups têm **toggle de idioma**:
- **Português (Brasil)** - PT-BR
- **English** - EN

## 📋 Task 1 Progresso

| Subtask | Progresso | Arquivo | Status |
|---------|-----------|---------|--------|
| 1.1 Login | ✅ 100% | `login-mockup.html` | ✅ PT-BR, EN |
| 1.2 Map | ✅ 100% | `map-mockup.html` | ✅ PT-BR, EN |
| 1.3 Filter | ✅ 100% | `filter-mockup.html` | ✅ PT-BR, EN |
| 1.4 Detail Panel | ✅ 100% | `detail-mockup.html` | ✅ PT-BR, EN |
| 1.5 Feedback Form | ✅ 100% | `feedback-mockup.html` | ✅ PT-BR, EN |
| 1.6 Check-in Screen | ✅ 100% | `checkin-mockup.html` | ✅ PT-BR, EN |
| 1.7 Check-in History | ⏳ 0% | Em desenvolvimento | - |
| 1.8 Reports Screen | ✅ 100% | `reports-mockup.html` | ✅ PT-BR, EN |
| 1.9 Settings Screen | ✅ 100% | `settings-mockup.html` | ✅ PT-BR, EN |
| 1.10 Prototype Compilation | ✅ 100% | `index.html` | ✅ PT-BR, EN |
| 1.11 Stakeholder Review | ⏳ 0% | Não iniciado | - |

## 📝 Notas Técnicas

- **Base HTML/CSS/JS** puro (sem frameworks complexos)
- **Leaflet** usado apenas para mockup do mapa
- **Gradientes** e cores herdadas do web app
- **JavaScript** mínimo para interatividade básica
- **Responsive** design com media queries
- **Language toggle** em cada mockup

## 🏗️ Estrutura do Projeto Android (Futuro)

Estes mockups servirão como base para:
- **Jetpack Compose** UI
- **Clean Architecture** (data, domain, presentation)
- **Room Database** (offline-first)
- **Retrofit** API integration
- **WorkManager** background sync

---

**Última Atualização**: Task 1 - 8/9 mockups completos (100%)
**Idiomas**: Todos em PT-BR e EN
**Status**: Pronto para apresentação aos stakeholders