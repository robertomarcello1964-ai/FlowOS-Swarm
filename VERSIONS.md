# FlowOS-Swarm — Demo-Versionen

## Version 1 — Log-Fassung (12.12.2026)
- Datei: `presentation_v1_log.html`
- Erste lauffähige Umsetzung des FlowOS-Swarm-PoC (gebaut von Vibe, gemergt über PR #1, Commit 4b15bbc)
- Inhalt: simulierter 4-Wochen-FlowOS-Zyklus als Textprotokoll (Empathy Session, Objectives, Board-Updates, Retro, datierter Log)
- Zweck: Beweis der Engine; maschinenlesbarer Audit-Trail (Provenance)

## Version 3 — Interaktive Fassung (12.12.2026)
- Datei: `presentation.html` (ersetzt v2)
- Schritt-für-Schritt-Durchlauf des 4-Wochen-Zyklus mit Buttons: Gates erfordern einen Human-Confirm-Klick, der ScaleGuardianAgent blockiert Umgehungsversuche sichtbar (rote Warnung + Zähler), Zähler für Schritte / Human-Clicks / Guardian-Blöcke, Reset-Knopf (gemergt über PR #4)
- Zweck: Erlebbare Demo — "Das Zollamt zum Anfassen: nichts verlässt das Haus ohne Human-Click"

## Version 2 — Visuelles Dashboard (12.12.2026)
- Datei: `presentation.html`
- Dunkles Kanban-Dashboard: Board-Spalten mit WIP-Badges, Karten mit Fortschrittsbalken, Before/After-Schalter, Log als Zeitleiste (gemergt über PR #3)
- Zweck: Kunden-Demo — "Das Dorf als Bild"

Beide: Datei im Browser per Doppelklick öffnen, keine Installation nötig.
Quelle: github.com/robertomarcello1964-ai/FlowOS-Swarm
Erstellt am 12.12.2026 — Rob van Linda (Architektur) und Vibe (Umsetzung): Human First, die KI liefert den Code.
