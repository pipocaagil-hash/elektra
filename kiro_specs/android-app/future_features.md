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

---

## Bug Fix: Ngrok Link Not Working

**Status:** Planned Fix

**Description:** The ngrok tunnel created by the launcher scripts may not be accessible from external networks due to port binding issues.

**Root Cause:** The Flask server may be binding to `127.0.0.1` (localhost) instead of `0.0.0.0`, which prevents ngrok from forwarding traffic properly.

**Current Scripts:**
- `scripts/run_v1_port_5000.py`
- `scripts/run_v2_port_5001.py`
- `run_with_ngrok.py`

**Fix Plan:**

1. **Update Flask Server Binding:**
   - Change `app.run(host='127.0.0.1', port=5000)` to `app.run(host='0.0.0.0', port=5000)`
   - This allows ngrok to properly forward external traffic

2. **Verify ngrok Configuration:**
   - Ensure ngrok is started after the Flask server is running
   - Add a small delay or health check before starting ngrok

3. **Add ngrok Health Check:**
   - Verify ngrok tunnel is created successfully
   - Log the public URL for easy access

**Implementation Steps:**

1. Update `src/core/web_server.py` to bind to `0.0.0.0`:
   ```python
   # Change from:
   app.run(host='127.0.0.1', port=port, debug=False)
   # To:
   app.run(host='0.0.0.0', port=port, debug=False)
   ```

2. Update launcher scripts to ensure proper startup order:
   ```python
   # Start Flask server in background
   # Wait for server to be ready
   # Start ngrok tunnel
   ```

3. Add error handling for ngrok startup failures

**Effort:** ~0.5-1 day
- Code changes: 0.25 day
- Testing: 0.25 day
- Documentation: 0.25 day

**Priority:** High - This is a blocking issue for remote access testing