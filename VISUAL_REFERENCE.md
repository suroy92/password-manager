# Visual UI Reference

## Layout Structure

```
╔═══════════════════════════════════════════════════════════════════════════╗
║  File   Security   View   Help                                            ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌─────────────┬──────────────────┬────────────────────────────────────┐ ║
║  │             │                  │                                    │ ║
║  │  🔐 Vault   │  🔍 Search...    │                                    │ ║
║  │             │                  │          Select an item            │ ║
║  │  🔑 Logins  │ ┌──────────────┐ │          to view details          │ ║
║  │  💳 Cards   │ │ 📦 Amazon    │ │              🔐                    │ ║
║  │  📝 Notes   │ │ Prime        │ │                                    │ ║
║  │  ⭐ Faves   │ │ scott@...    │ │                                    │ ║
║  │             │ └──────────────┘ │                                    │ ║
║  │ Categories  │ ┌──────────────┐ │                                    │ ║
║  │             │ │ 🍎 Apple TV+ │ │                                    │ ║
║  │ 🔴 Import   │ │ scott@...    │ │                                    │ ║
║  │ 📱 Social   │ └──────────────┘ │                                    │ ║
║  │ 📺 Stream   │ ┌──────────────┐ │                                    │ ║
║  │ 🛠️ Work     │ │ 🏰 Disney+   │ │                                    │ ║
║  │             │ │ scott@...    │ │                                    │ ║
║  │             │ └──────────────┘ │                                    │ ║
║  │             │ ┌──────────────┐ │                                    │ ║
║  │             │ │ 📺 Hulu      │ │                                    │ ║
║  │             │ │ scott@...    │ │                                    │ ║
║  │             │ └──────────────┘ │                                    │ ║
║  │             │                  │                                    │ ║
║  │   ┌───────┐ │                  │                                    │ ║
║  │   │➕ New  │ │                  │                                    │ ║
║  │   │ item  │ │                  │                                    │ ║
║  │   └───────┘ │                  │                                    │ ║
║  └─────────────┴──────────────────┴────────────────────────────────────┘ ║
║                                                                            ║
╚═══════════════════════════════════════════════════════════════════════════╝
```

## When Item Selected

```
╔═══════════════════════════════════════════════════════════════════════════╗
║  File   Security   View   Help                                            ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌─────────────┬──────────────────┬────────────────────────────────────┐ ║
║  │             │                  │                                    │ ║
║  │  🔐 Vault   │  🔍 Search...    │  📺 Hulu              ⭐ ✏️ ⋯     │ ║
║  │             │                  │  ─────────────────────────────     │ ║
║  │  🔑 Logins  │ ┌──────────────┐ │                                    │ ║
║  │  💳 Cards   │ │ 📦 Amazon    │ │  WEBSITE                           │ ║
║  │  📝 Notes   │ │ Prime        │ │  www.hulu.com                      │ ║
║  │  ⭐ Faves   │ │ scott@...    │ │  ────────────────────────────      │ ║
║  │             │ └──────────────┘ │                                    │ ║
║  │ Categories  │ ┌──────────────┐ │  USERNAME                          │ ║
║  │             │ │ 🍎 Apple TV+ │ │  scottlaw@gmail.com          📋    │ ║
║  │ 🔴 Import   │ │ scott@...    │ │  ────────────────────────────      │ ║
║  │ 📱 Social   │ └──────────────┘ │                                    │ ║
║  │ 📺 Stream   │ ┌──────────────┐ │  PASSWORD                          │ ║
║  │ 🛠️ Work     │ │ 🏰 Disney+   │ │  •••••••••••                📋    │ ║
║  │             │ │ scott@...    │ │  ────────────────────────────      │ ║
║  │             │ └──────────────┘ │                                    │ ║
║  │             │ ┌──────────────┐ │  ONE-TIME PASSWORD                 │ ║
║  │             │ │ 📺 Hulu   ◄──┼─┤  806 094                           │ ║
║  │             │ │ scott@...    │ │  ────────────────────────────      │ ║
║  │             │ └──────────────┘ │                                    │ ║
║  │             │                  │  CATEGORY                          │ ║
║  │   ┌───────┐ │                  │  Streaming                         │ ║
║  │   │➕ New  │ │                  │  ────────────────────────────      │ ║
║  │   │ item  │ │                  │                                    │ ║
║  │   └───────┘ │                  │  LAST MODIFIED                     │ ║
║  └─────────────┴──────────────────┤  2022-08-02                        │ ║
║                                   └────────────────────────────────────┘ ║
╚═══════════════════════════════════════════════════════════════════════════╝
```

## Color Scheme Preview

### Dark Mode (Default)
```
┌────────────────────────────────────────┐
│ Background:    #0f131a  ████████████   │ Navy Black
│ Card BG:       #141b24  ████████████   │ Slightly lighter
│ Header BG:     #1a2130  ████████████   │ Sidebar
│ Primary:       #ff6b4a  ████████████   │ Orange-red (Buttons, Selected)
│ Accent:        #3bc9db  ████████████   │ Cyan (Highlights)
│ Text:          #e9eef5  ████████████   │ Light gray
│ Border:        #1f2937  ████████████   │ Subtle separation
│ Disabled:      #6b7280  ████████████   │ Inactive text
└────────────────────────────────────────┘
```

## Component States

### Navigation Button States
```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ 🔑 Logins    │  │ 🔑 Logins    │  │ 🔑 Logins    │
│   Normal     │  │   Hover      │  │   Selected   │
│  Transparent │  │  #1a2130     │  │  #ff6b4a     │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Item List States
```
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ 📺 Hulu          │  │ 📺 Hulu          │  │ 📺 Hulu          │
│ scottlaw@...     │  │ scottlaw@...     │  │ scottlaw@...     │
│    Normal        │  │    Hover         │  │    Selected      │
│  Transparent     │  │  #1a2130         │  │  #ff6b4a         │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

### Search Input
```
┌────────────────────────────────┐
│ 🔍  Search...                  │  ← Placeholder
└────────────────────────────────┘

┌────────────────────────────────┐
│ 🔍  hulu                       │  ← Active (cyan border)
└────────────────────────────────┘
```

### Action Buttons
```
┌────┐ ┌────┐ ┌────┐
│ ⭐ │ │ ✏️ │ │ ⋯  │  ← Circular, subtle border
└────┘ └────┘ └────┘
```

### Copy Buttons
```
  USERNAME
  scottlaw@gmail.com     ┌────┐
  ───────────────────    │ 📋 │  ← Small, circular
                         └────┘
```

## Icon Mapping

The UI automatically detects service names and assigns icons:

```python
Service Name        Icon    Service Name      Icon
─────────────────────────   ──────────────────────
Amazon              📦      Spotify           🎵
Apple               🍎      Twitch            🎮
Disney              🏰      YouTube           📹
HBO                 🎬      Facebook          📘
Hulu                📺      Twitter           🐦
Netflix             🎥      Instagram         📷
Spotify             🎵      GitHub            💻
NFL                 🏈      Gmail             📧
Default             🔑      Google            🔍
Credit Cards        💳      LinkedIn          💼
Notes               📝      Microsoft         🪟
```

## Responsive Behavior

```
Window Width: 1400px+ (Recommended)
├─ Sidebar: 250px (Fixed)
├─ Item List: 350px (Fixed minimum, can grow slightly)
└─ Detail: Remaining space (Flexible, scrollable)

Window Width: 1000px (Minimum usable)
├─ Sidebar: 250px (Fixed)
├─ Item List: 350px (Minimum)
└─ Detail: 400px (Minimum)
```

## Typography

```
Font Family: Segoe UI (Windows native)

Sizes:
  - App Title: 16px Bold
  - Nav Items: 13px Normal/Bold (selected)
  - Item Titles: 11px Bold
  - Item Subtitles: 9px Normal
  - Detail Title: 18px Bold
  - Field Labels: 9px Bold Uppercase
  - Field Values: 11px Normal
  - Search: 13px Normal
```
