# Kart Management System - User Guide

## Table of Contents
1. [Daily Setup](#daily-setup)
2. [Customer Arrives (New Booking)](#customer-arrives-new-booking)
3. [Race Session Management](#race-session-management)
4. [Public Scoreboard](#public-scoreboard)
5. [End of Day](#end-of-day)

---

## Daily Setup

### Step 1: Check Kart Fleet
**URL:** http://127.0.0.1:8000/staff/karts/

| Status | Action |
|--------|--------|
| Available | Ready to use |
| Maintenance | Mark available if fixed |
| Retired | Not usable |

**To toggle status:** Click "Mark maintenance" or "Mark available"

---

### Step 2: Generate Time Slots (if needed)
**Command:**
```bash
uv run manage.py generate_slots --days 7
```

This creates time slots for the next 7 days from your templates.

---

### Step 3: View Dashboard
**URL:** http://127.0.0.1:8000/staff/

You'll see today's slots like:
```
┌────────────────────────────────────────┐
│ 10:00    10 min · 0/10 booked  [Book] │
│ 10:30    10 min · 0/10 booked  [Book] │
│ 11:00    10 min · 0/10 booked  [Book] │
└────────────────────────────────────────┘
```

**X/10 booked** = Number of drivers booked / Total capacity

---

## Customer Arrives (New Booking)

### Option A: Returning Customer

1. **Go to:** http://127.0.0.1:8000/staff/drivers/
2. **Search** by phone number in the search box
3. **Click on driver name** to view profile
4. Check **waiver status**

### Option B: New Customer

1. **Go to:** http://127.0.0.1:8000/staff/drivers/new/
2. **Fill the form:**
   - Name: Customer's full name
   - Phone: Unique phone number
   - Waiver signed: ☑️ Check this
   - Waiver signed date: Today's date (click calendar)
   - Email: Optional
3. **Click "Save"**

---

### Create Booking

1. **On Dashboard,** find an empty slot
2. **Click "Book Driver"** button on that slot
3. **Select driver** from dropdown
4. **Enter amount** (e.g., 500)
5. **Click "Create booking"**

**Success:** You'll be redirected back to dashboard

---

### Take Payment

After creating booking, you'll see the driver in the slot's session page.

To mark as paid:
1. Go to session run page (click the time)
2. Find the booking row
3. Enter amount in box
4. Select method: Cash/Card
5. Click **"Mark paid"**

---

## Race Session Management

### Before Race Starts

**Go to session page:** Click the **time** on dashboard (e.g., "10:00")

**URL format:** `/staff/racing/slot/X/run/`

You'll see a table:
```
┌──────────┬────────┬──────────┬──────────────┬──────────┐
│ Driver   │ Kart   │ Check-in │ Laps         │ Best Lap │
├──────────┼────────┼──────────┼──────────────┼──────────┤
│ Vinu     │ [Assign│ [Checkin]│ [textarea]   │ —        │
│ Ravi     │ [Assign│ [Checkin]│ [textarea]   │ —        │
└──────────┴────────┴──────────┴──────────────┴──────────┘
```

---

### Step 1: Check-in

For each driver:
1. Click **"Check in"** button
2. Driver is now marked as present
3. System records check-in time

---

### Step 2: Assign Kart

For each driver:
1. **Select kart number** from dropdown
2. Click **"Assign"**
3. Kart is reserved for this driver in this slot

**⚠️ Important:** Only "Available" karts show in dropdown. Already assigned karts in this slot won't appear.

---

### Step 3: Race Happens (Physical Track)

Drivers race on the actual go-kart track.

You (staff) record lap times using:
- Stopwatch
- Timing system
- Manual observation

---

### Step 4: Enter Lap Times

**For each driver:**

1. In the **Laps** column, click the textarea
2. **Type lap times** - one per line (in seconds):
   ```
   45.2
   44.8
   45.0
   43.9
   ```
3. Click **"Add"** button

**What system does:**
- Converts to milliseconds (45200, 44800, etc.)
- Calculates best lap (43.9s = 43900ms)
- Updates position relative to other drivers
- Shows "Best: 43900 ms" in column

---

### Step 5: Add More Laps (Optional)

You can add laps **multiple times**:

**First entry:**
```
45.2
44.8
```
→ Best: 44.8s

**Second entry:**
```
44.5
44.2
```
→ Best: 44.2s (updated automatically!)

All laps are saved, but only best counts for position.

---

### Step 6: Finalize Session

When race is complete and all laps entered:

1. Click **"Finalize session"** button at bottom
2. **Confirm:** Results are locked
3. Slot status changes to "FINALIZED"

**⚠️ After finalize:**
- ✅ Results are official
- ❌ Cannot add/edit laps anymore
- 📺 Scoreboard shows final results

---

## Public Scoreboard

### TV Display URL

```
http://127.0.0.1:8000/scoreboard/X/
```

Replace X with slot ID (usually 1, 2, 3, etc.)

---

### What It Shows

```
┌───────────────────────────────────────┐
│  LIVE — 2026-04-06 10:00              │
├────┬───────────────┬──────┬───────────┤
│ Pos│ Driver        │ Kart │ Best      │
├────┼───────────────┼──────┼───────────┤
│  1 │ Vinu          │ #1   │ 43900 ms  │
│  2 │ Ravi          │ #2   │ 44800 ms  │
│  3 │ Sanjay        │ #3   │ 45200 ms  │
└────┴───────────────┴──────┴───────────┘
```

**Features:**
- 🔄 Auto-refreshes every **3 seconds**
- 📊 Updates live as you add laps
- 🏆 Shows positions 1st, 2nd, 3rd...
- 📺 Perfect for TV/monitor display

---

### Setup for TV

1. Open browser on TV/monitor
2. Go to scoreboard URL
3. Press **F11** for full-screen
4. Leave it running - updates automatically!

---

## End of Day

### Summary Check

1. **All slots finalized?**
   - Go to `/admin/track_sessions/slot/`
   - Check status column

2. **Review results:**
   - Check each scoreboard for winners

3. **Kart maintenance:**
   - Mark any karts needing repair as "Maintenance"

---

## Quick Reference URLs

| Purpose | URL |
|---------|-----|
| **Dashboard** | http://127.0.0.1:8000/staff/ |
| **Add Driver** | http://127.0.0.1:8000/staff/drivers/new/ |
| **All Drivers** | http://127.0.0.1:8000/staff/drivers/ |
| **Karts** | http://127.0.0.1:8000/staff/karts/ |
| **Scoreboard** | http://127.0.0.1:8000/scoreboard/1/ |
| **Admin** | http://127.0.0.1:8000/admin/ |

---

## Common Issues & Solutions

### "This driver is already booked for this slot"
**Cause:** Driver already has a booking in that time slot
**Solution:** Choose a different driver or different slot

### "Slot at capacity"
**Cause:** 10/10 drivers already booked
**Solution:** Choose a different time slot

### Kart not showing in dropdown
**Cause:** Kart is "Maintenance", "Retired", or already assigned in this slot
**Solution:** Check kart status at `/staff/karts/`

### Cannot add laps after finalize
**Cause:** Session is finalized (locked)
**Solution:** Cannot undo - create new slot for additional races

---

## Summary Flowchart

```
CUSTOMER ARRIVES
       ↓
  New or Returning?
   ↓           ↓
Create Driver  Search
   ↓           ↓
   └──────┬────┘
          ↓
    Check Waiver
          ↓
    Book into Slot
          ↓
    Take Payment
          ↓
    RACE TIME
          ↓
    ┌─────┴─────┐
    ↓     ↓     ↓
 Check  Assign  Enter
  In    Kart    Laps
    └─────┬─────┘
          ↓
    Finalize Session
          ↓
    Results on TV!
```

---

## Support

For technical issues, check:
1. Server is running: `uv run manage.py runserver`
2. You're logged in as staff
3. Slots are generated: `uv run manage.py generate_slots --days 7`
