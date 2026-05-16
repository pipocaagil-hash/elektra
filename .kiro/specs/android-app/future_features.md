# Future Features for Android App

This document outlines optional future features for the Android app, ranked by complexity (Low to High).

---

## 1. Favorite Routes Saved

**Complexity: Low**

**Description:** Allow users to save frequently used routes (e.g., "Home to Work", "Home to Supermarket") for quick access.

**Implementation:**
- Add `favorites` table to local Room database
- Store route details (origin, destination, name, timestamps)
- Add UI to view, edit, and delete saved favorites
- Sync favorites with backend API (optional)

**Effort:** ~2-3 days
- Database schema: 0.5 day
- Repository and API integration: 1 day
- UI implementation: 1 day

---

## 2. Recharge History Screen

**Complexity: Low**

**Description:** Display a history of charging sessions with timestamps, locations, and duration.

**Implementation:**
- Add `recharge_history` table to local Room database
- Store session data (charging point ID, start/end time, duration, energy delivered)
- Add UI list view with filtering by date
- Sync history with backend API (optional)

**Effort:** ~2-3 days
- Database schema: 0.5 day
- Repository and API integration: 1 day
- UI implementation: 1 day

---

## 3. Support Screen (Email to Devs)

**Complexity: Low**

**Description:** In-app support screen to send emails to developers/support team.

**Implementation:**
- Create support screen with subject, message, and optional screenshot
- Use Android Intent to open email client
- Pre-fill recipient, subject, and message body
- Optional: Attach app version and device info

**Effort:** ~1 day
- UI implementation: 0.5 day
- Email intent integration: 0.5 day

---

## 4. Touch-Only Interaction (Start/End Points)

**Complexity: Medium**

**Description:** Allow users to set starting point and destination using only touch interactions on the map (no keyboard input).

**Implementation:**
- Implement map tap to set starting point
- Implement long-press to set destination
- Auto-find nearest charging point to tapped location
- Visual feedback for selected points
- Route calculation after both points are set

**Effort:** ~3-4 days
- Map interaction logic: 1 day
- Nearest point detection: 1 day
- UI feedback: 0.5 day
- Route calculation integration: 0.5 day

---

## 5. Local-External Database Mirroring & Sync

**Complexity: High**

**Description:** Full bidirectional synchronization between local database (phone) and external database (backend server).

**Implementation:**
- Implement conflict resolution strategy (server wins, last-write-wins, etc.)
- Add sync queue for offline changes
- Implement change tracking (timestamps, version numbers)
- Add sync status indicators
- Handle edge cases (network failures, data corruption)

**Effort:** ~1-2 weeks
- Sync architecture design: 2 days
- Conflict resolution: 2 days
- Change tracking: 2 days
- UI sync indicators: 1 day
- Testing and edge cases: 3 days

---

## Complexity Ranking Summary

| Rank | Feature | Complexity | Effort | Priority |
|------|---------|------------|--------|----------|
| 1 | Support Screen (Email) | Low | ~1 day | High |
| 2 | Favorite Routes | Low | ~2-3 days | Medium |
| 3 | Recharge History | Low | ~2-3 days | Medium |
| 4 | Touch-Only Interaction | Medium | ~3-4 days | Medium |
| 5 | Local-External Sync | High | ~1-2 weeks | Low |

---

## Implementation Recommendations

### Phase 1 (Quick Wins - Low Complexity)
1. **Support Screen** - High user value, minimal effort
2. **Favorite Routes** - Improves UX, easy to implement
3. **Recharge History** - Useful for tracking, straightforward

### Phase 2 (Enhanced UX - Medium Complexity)
4. **Touch-Only Interaction** - Better mobile experience, moderate effort

### Phase 3 (Advanced Features - High Complexity)
5. **Local-External Sync** - Complex but powerful, requires careful design

---

## Notes

- Features marked as "Low" complexity still require proper testing and edge case handling
- The local-external sync feature should be carefully planned to avoid data corruption
- Consider implementing a feature flag system to enable/disable features during development
- User feedback should guide which features to prioritize in each phase