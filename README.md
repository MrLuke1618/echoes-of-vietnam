# Echoes of Vietnam

**Genre:** Cultural Action-Adventure & 34-Province Mini-Game Anthology  
**Play on Google Playground:** https://playground.google/g/GcJTxO

## Elevator Pitch
Peacefully journey from North to South across all **34 post-merger provinces and cities of Vietnam** across 6 cultural regions—with zero enemies or game-over states. Illuminate Spirit Shrines, master **34 unique real-time Canvas mini-games**, complete NPC and animal behavioral quests, unlock **12 pure ground-up hero outfits** that evolve into **Tier II Sacred Halos** and **Tier III Celestial Spirit Wings**, listen to a **15-song Multi-Instrument Regional Vietnamese Music Box**, and capture **HUD-free 1280×720 JPEG** memories in Photo Mode across **22 languages**.

## Controls
| Action | Desktop | Mobile |
| --- | --- | --- |
| Move Left / Right | `A` / `D` or `←` / `→` | On-screen D-Pad |
| Interact (Shrine / Craft / NPC / Gate) | `E` Key | Interact Button |
| Ring Chime (Hidden Echoes & Pets) | `Space` / `J` / Click | Chime Button |
| Lotus Dash | `Shift` / `K` | Dash Button |
| Outfits & Studio | `O` (Cycle) · `P` (Studio) | Outfit Studio Button |
| HUD-Free Photo Mode | `C` (Toggle) · `1`–`6` (Stances) · `Enter`/`F` (Save JPEG) · `G` (Album) | Photo / Album Buttons |
| 15-Song Regional Music Box | `M` Key or Music Box Pill | Music Box Pill |

## Engineering & Artistic Highlights
- **34-Province North-to-South Geography (`levelsData.ts`):** Authentic Vietnamese province names with full diacritics preserved across all 22 languages (`i18n.ts`).
- **34 Real-Time Canvas Mini-Games (`MiniGameModal.tsx`):** Every stop unlocks a bespoke interactive craft or folk mechanic with strict box-fitted UI containment (`drawFittedCardText`, `drawFittedPillText`).
- **15-Song Crossfaded Music Box (`SeamlessBgmPlayer.tsx`):** Dual-deck 2.8-second equal-power crossfading layered with real-time Web Audio *Đàn Bầu* monochord, *Đàn Tranh*, bamboo flute, and highland gong synthesis.
- **Spatial Biome Rule Engine (`App.tsx`):** Architectural Emerald Lotus Pond basins confine Golden Koi cleanly inside the water while keeping flowers ground-anchored and 8 regional NPCs biome-matched.

---
@2026 Developed by MrLuke1618. YouTube: https://www.youtube.com/@luke1618gamer/ | TikTok: https://www.tiktok.com/@hoangcao2704 | GitHub: https://github.com/MrLuke1618/
